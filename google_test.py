import os
import re
import requests
from dotenv import load_dotenv


# ============================================================
# CONFIGURATION
# ============================================================

load_dotenv()

API_KEY = os.getenv("GOOGLE_FACTCHECK_API_KEY")

BASE_URL = "https://factchecktools.googleapis.com/v1alpha1/claims:search"


# Search terms used to FIND Trump fact-checks.
# These do NOT automatically make a result valid.
SEARCHES = [
    "Donald Trump said",
    "Donald Trump claimed",
    "Donald Trump stated",
    "Donald Trump announced",
    "Donald Trump promised",
    "Trump said",
    "Trump claimed",
    "Trump stated",
    "Trump announced",
    "Trump promised",
]


# ============================================================
# VERDICTS
# ============================================================

BAD_RATINGS = {
    "false",
    "mostly false",
    "pants on fire",
    "misleading",
    "unsupported",
    "incorrect",
    "mostly incorrect",
    "false claim",
    "falsehood",
    "inaccurate",
    "dubious",
    "mostly misleading",
    "false.",
    "misleading.",
    "unsupported.",
    "incorrect.",
    "dubious.",
    "this is misleading",
    "this is misleading.",
}


# ============================================================
# SEARCH GOOGLE FACT CHECK API
# ============================================================

def search_claims(query):

    params = {
        "query": query,
        "key": API_KEY,
        "pageSize": 100,
    }

    response = requests.get(
        BASE_URL,
        params=params,
        timeout=30,
    )

    response.raise_for_status()

    return response.json()


# ============================================================
# NORMALIZE TEXT
# ============================================================

def normalize(text):

    if not text:
        return ""

    text = text.lower().strip()

    # Normalize curly apostrophes
    text = text.replace("’", "'")
    text = text.replace("‘", "'")
    text = text.replace("“", '"')
    text = text.replace("”", '"')

    # Normalize whitespace
    text = re.sub(r"\s+", " ", text)

    return text


# ============================================================
# CHECK VERDICT
# ============================================================

def is_bad_verdict(rating):

    rating = normalize(rating)

    if not rating:
        return False

    if rating in BAD_RATINGS:
        return True

    # Handle ratings such as:
    #
    # "False. According to..."
    # "This is misleading."
    # "Mostly False."
    #
    if rating.startswith("false"):
        return True

    if rating.startswith("mostly false"):
        return True

    if rating.startswith("misleading"):
        return True

    if rating.startswith("this is misleading"):
        return True

    if rating.startswith("unsupported"):
        return True

    if rating.startswith("incorrect"):
        return True

    if rating.startswith("dubious"):
        return True

    if rating.startswith("inaccurate"):
        return True

    return False


# ============================================================
# REJECT CLAIMS THAT ARE ABOUT TRUMP
# ============================================================

def claim_is_about_trump_not_by_trump(claim):

    text = normalize(claim)

    if not text:
        return True

    patterns = [

        # Claims saying Trump announced/promised/did something
        r"^donald trump announced\b",
        r"^president trump announced\b",
        r"^us president donald trump announced\b",
        r"^former president donald trump announced\b",
        r"^trump announced\b",

        r"^donald trump promised\b",
        r"^president trump promised\b",
        r"^us president donald trump promised\b",
        r"^former president donald trump promised\b",
        r"^trump promised\b",

        # Claims about Trump's status/actions
        r"^donald trump was\b",
        r"^donald trump is\b",
        r"^donald trump has\b",
        r"^donald trump did\b",
        r"^donald trump did not\b",

        r"^president trump was\b",
        r"^president trump is\b",
        r"^president trump has\b",
        r"^president trump did\b",
        r"^president trump did not\b",

        r"^us president donald trump was\b",
        r"^us president donald trump is\b",
        r"^us president donald trump has\b",
        r"^us president donald trump did\b",

        r"^former president donald trump was\b",
        r"^former president donald trump is\b",
        r"^former president donald trump has\b",
        r"^former president donald trump did\b",

        # Social-media claims
        r"^donald trump posted\b",
        r"^trump posted\b",
        r"^president trump posted\b",

        r"^donald trump tweeted\b",
        r"^trump tweeted\b",

        # Videos/posts claiming something about Trump
        r"^video shows trump\b",
        r"^video falsely shows trump\b",
        r"^video claims trump\b",
        r"^video falsely claims trump\b",

        r"^posts claim trump\b",
        r"^post claims trump\b",
        r"^social media claims trump\b",

        # Campaign/plans
        r"^donald trump's campaign\b",
        r"^trump's campaign\b",
        r"^trump campaign\b",

        r"^trump plans to\b",
        r"^donald trump plans to\b",
        r"^trump planned to\b",
        r"^donald trump planned to\b",

        # Actions attributed to Trump
        r"^donald trump declared\b",
        r"^president trump declared\b",
        r"^us president donald trump declared\b",
        r"^trump declared\b",

        r"^donald trump ordered\b",
        r"^president trump ordered\b",
        r"^trump ordered\b",

        r"^donald trump banned\b",
        r"^president trump banned\b",
        r"^trump banned\b",

        # Third-party claims
        r"^biden says trump\b",
        r"^biden claims trump\b",
        r"^biden said trump\b",

        r"^pelosi says trump\b",
        r"^pelosi claims trump\b",
        r"^pelosi said trump\b",

        r"^gillibrand attacks trump\b",
        r"^gillibrand says trump\b",

        r"^hannity says trump\b",
        r"^sean hannity\b",

        r"^claimed that trump\b",
        r"^claims that trump\b",
        r"^claimed trump\b",
        r"^claims trump\b",

        r"^says donald trump\b",
        r"^says president trump\b",

        # Attacks against Trump
        r"^attacks trump\b",
        r"^attacked trump\b",
        r"^criticizes trump\b",
        r"^criticized trump\b",
        r"^accuses trump\b",
        r"^accused trump\b",
    ]

    for pattern in patterns:

        if re.search(pattern, text):
            return True

    return False

# ============================================================
# DETERMINE WHETHER CLAIM IS ACTUALLY ATTRIBUTED TO TRUMP
# ============================================================

def looks_like_direct_trump_claim(claim, title):

    claim_text = normalize(claim)
    review_title = normalize(title)

    if not claim_text:
        return False

    # --------------------------------------------------------
    # STEP 1
    # Reject obvious claims ABOUT something Trump supposedly did.
    #
    # These are not statements made by Trump.
    # --------------------------------------------------------

    if claim_is_about_trump_not_by_trump(claim_text):
        return False

    # --------------------------------------------------------
    # STEP 2
    # Strongest evidence:
    #
    # The claim itself is a direct quotation.
    #
    # Example:
    # "Inflation is plummeting."
    #
    # This is much stronger evidence than simply seeing
    # "Trump" somewhere in the fact-check title.
    # --------------------------------------------------------

    if claim_text.startswith('"') and claim_text.count('"') >= 2:
        return True

    if claim_text.startswith("'") and claim_text.count("'") >= 2:
        return True

    # --------------------------------------------------------
    # STEP 3
    # Quoted material appearing inside the claim.
    #
    # Example:
    #
    # Trump said "inflation is plummeting."
    #
    # But don't accept merely because the claim contains
    # quotation marks.
    # --------------------------------------------------------

    if claim_text.count('"') >= 2:

        attribution_patterns = [

            r"\btrump said\b",
            r"\btrump says\b",
            r"\btrump claimed\b",
            r"\btrump claims\b",
            r"\btrump stated\b",
            r"\btrump states\b",
            r"\btrump announced\b",
            r"\btrump promised\b",

            r"\bdonald trump said\b",
            r"\bdonald trump says\b",
            r"\bdonald trump claimed\b",
            r"\bdonald trump claims\b",
            r"\bdonald trump stated\b",
            r"\bdonald trump announced\b",
            r"\bdonald trump promised\b",

            r"\bpresident trump said\b",
            r"\bpresident trump claimed\b",
            r"\bpresident trump stated\b",
            r"\bpresident trump announced\b",
            r"\bpresident trump promised\b",
        ]

        for pattern in attribution_patterns:

            if re.search(pattern, claim_text):

                return True

    # --------------------------------------------------------
    # STEP 4
    # Claims without quotation marks.
    #
    # These require strong attribution from the fact-check
    # title AND must not describe an alleged action.
    # --------------------------------------------------------

    title_attribution_patterns = [

        "trump says",
        "trump claims",
        "trump stated",
        "trump said",

        "donald trump says",
        "donald trump claims",
        "donald trump stated",
        "donald trump said",

        "president trump says",
        "president trump claims",
        "president trump stated",
        "president trump said",

        "trump's claims",
        "trump's statements",
        "trump's remarks",
        "trump's comments",

        "factchecking trump",
        "fact-checking trump",
        "fact check trump",

        "trump's speech",
        "trump's address",
        "trump's rally",
        "trump's interview",
    ]

    for pattern in title_attribution_patterns:

        if pattern in review_title:

            return True

    # --------------------------------------------------------
    # STEP 5
    # Everything else is rejected.
    #
    # This is intentional.
    #
    # We would rather miss some claims than flood the results
    # with claims ABOUT Trump.
    # --------------------------------------------------------

    return False

# ============================================================
# ADD RESULT
# ============================================================

def add_result(results, claim_text, review):

    rating = review.get(
        "textualRating",
        ""
    ).strip()

    if not is_bad_verdict(rating):

        return

    title = review.get(
        "title",
        ""
    ).strip()

    if not looks_like_direct_trump_claim(
        claim_text,
        title
    ):

        return

    url = review.get(
        "url",
        ""
    ).strip()

    if not url:

        return

    publisher = review.get(
        "publisher",
        {}
    )

    source = publisher.get(
        "name",
        "Unknown"
    )

    # --------------------------------------------------------
    # Normalize claim for duplicate detection
    # --------------------------------------------------------

    normalized_claim = normalize(claim_text)

    duplicate_key = normalized_claim

    # --------------------------------------------------------
    # Store result
    # --------------------------------------------------------

    results[duplicate_key] = {

        "claim": claim_text,

        "verdict": rating,

        "source": source,

        "title": title,

        "url": url,
    }


# ============================================================
# MAIN TEST
# ============================================================

def main():

    if not API_KEY:

        print()
        print(
            "ERROR: GOOGLE_FACTCHECK_API_KEY "
            "is missing from .env"
        )

        return

    results = {}

    print()
    print("=" * 60)
    print("TRUMP CLAIM FILTER TEST")
    print("=" * 60)

    # --------------------------------------------------------
    # SEARCH
    # --------------------------------------------------------

    for query in SEARCHES:

        print()
        print("Searching:", query)

        try:

            data = search_claims(query)

        except requests.RequestException as e:

            print(
                "ERROR:",
                e
            )

            continue

        except Exception as e:

            print(
                "ERROR:",
                e
            )

            continue

        claims = data.get(
            "claims",
            []
        )

        print(
            "Results:",
            len(claims)
        )

        # ----------------------------------------------------
        # PROCESS CLAIMS
        # ----------------------------------------------------

        for claim in claims:

            claim_text = claim.get(
                "text",
                ""
            ).strip()

            if not claim_text:

                continue

            reviews = claim.get(
                "claimReview",
                []
            )

            for review in reviews:

                add_result(
                    results,
                    claim_text,
                    review
                )

    # ========================================================
    # OUTPUT
    # ========================================================

    print()
    print()
    print("=" * 60)
    print("FILTERED TRUMP CLAIMS")
    print("=" * 60)

    print()

    print(
        "Total candidates:",
        len(results)
    )

    number = 1

    for item in results.values():

        print()
        print("-" * 60)

        print(
            f"[{number}] CLAIM:"
        )

        print(
            item["claim"]
        )

        print(
            "VERDICT:",
            item["verdict"]
        )

        print(
            "SOURCE:",
            item["source"]
        )

        print(
            "TITLE:",
            item["title"]
        )

        print(
            "URL:",
            item["url"]
        )

        number += 1

    print()
    print("=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)


# ============================================================
# START PROGRAM
# ============================================================

if __name__ == "__main__":
    main()