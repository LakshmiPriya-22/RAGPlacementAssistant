def route_query(query: str) -> str:
    """
    Route query to 'db' (ChromaDB RAG) or 'web' (web search).

    DB handles all placement-domain questions.
    Web handles current events, news, trending jobs etc.
    """

    placement_keywords = [
        # companies
        "tcs", "infosys", "amazon", "google", "microsoft", "wipro",
        "deloitte", "accenture", "flipkart", "cognizant", "capgemini",
        "ibm", "adobe", "oracle", "sap", "hcl", "tech mahindra",
        "qualcomm", "intel", "samsung",

        # placement concepts
        "package", "lpa", "salary", "ctc", "offer",
        "placement", "campus", "recruitment", "hiring",
        "eligibility", "criteria", "qualify", "cutoff",
        "cgpa", "gpa", "percentage", "backlog", "arrear",
        "bond", "service agreement",

        # interview / prep
        "interview", "round", "aptitude", "coding", "dsa",
        "data structure", "algorithm", "system design", "oops",
        "resume", "hr", "technical",

        # roles
        "analyst", "engineer", "developer", "sde", "role", "position",
    ]

    q = query.lower()

    for keyword in placement_keywords:
        if keyword in q:
            return "db"

    return "web"