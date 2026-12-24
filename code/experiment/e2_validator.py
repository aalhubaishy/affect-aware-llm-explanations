"""E2 structured output schemas and rule-based validator.

Extracted verbatim from the original Colab notebook
(archive/LLM_Explanation_Experiment_Colab.ipynb, cells 59-83);
only the final definition of each function or constant is kept.
The validator checks predefined structured fields only; it does not
verify the free-text explanation.
"""

from decimal import Decimal, ROUND_HALF_UP
import copy
import json
import math
import re

# --- from notebook cell 39 ---
NUMERICAL_TOLERANCE = 1e-4


# --- from notebook cell 60 ---
def extract_decimal_numbers(text):
    """
    Extract standalone decimal numbers from an explanation.

    Excludes integers embedded in identifiers such as US7 or P12.
    """
    pattern = r"(?<![A-Za-z0-9])[-+]?\d*\.\d+(?![A-Za-z0-9])"

    return [
        float(match)
        for match in re.findall(pattern, text)
    ]


# --- from notebook cell 60 ---
def extract_evidence_numbers(value):
    """
    Recursively collect numerical values from case evidence.
    Booleans are excluded.
    """
    numbers = []

    if isinstance(value, dict):
        for item in value.values():
            numbers.extend(extract_evidence_numbers(item))

    elif isinstance(value, list):
        for item in value:
            numbers.extend(extract_evidence_numbers(item))

    elif isinstance(value, (int, float)) and not isinstance(value, bool):
        numbers.append(float(value))

    return numbers


# --- from notebook cell 60 ---
def check_numerical_mentions(explanation, evidence, tolerance=1e-4):
    """
    Diagnostic check only: compares mentioned decimal values
    with values present in the evidence.
    """
    mentioned = extract_decimal_numbers(explanation)
    evidence_numbers = extract_evidence_numbers(evidence)

    results = []

    for number in mentioned:
        matched = any(
            math.isclose(
                number,
                reference,
                rel_tol=0,
                abs_tol=tolerance
            )
            for reference in evidence_numbers
        )

        results.append({
            "mentioned_number": number,
            "matched_in_evidence": matched
        })

    return results


# --- from notebook cell 61 ---
def extract_decimal_mentions(text):
    pattern = r"(?<![A-Za-z0-9])[-+]?(?:\d+\.\d+|\.\d+)(?![A-Za-z0-9])"
    return re.findall(pattern, text)


# --- from notebook cell 61 ---
def matches_reported_precision(reported_text, reference):
    """
    Compare a reported decimal with a reference value
    at the precision explicitly used in the explanation.
    """
    reported = Decimal(reported_text)
    decimal_places = len(reported_text.split(".")[1])

    quantum = Decimal("1").scaleb(-decimal_places)

    rounded_reference = Decimal(str(reference)).quantize(
        quantum,
        rounding=ROUND_HALF_UP
    )

    return reported == rounded_reference


# --- from notebook cell 61 ---
def check_rounded_numerical_mentions(explanation, evidence):
    mentioned = extract_decimal_mentions(explanation)
    evidence_numbers = extract_evidence_numbers(evidence)

    results = []

    for reported_text in mentioned:
        matched = any(
            matches_reported_precision(reported_text, reference)
            for reference in evidence_numbers
        )

        results.append({
            "reported_value": reported_text,
            "matches_evidence_at_reported_precision": matched
        })

    return results


# --- from notebook cell 62 ---
def check_story_weight_pairs(explanation, evidence):
    """
    Validate explicit US-to-weight associations.

    Recognizes expressions such as:
    - US7 has a weight of 0.177
    - US7: 0.177
    - US7 (0.177)

    Does not attempt to interpret every possible
    natural-language relationship.
    """

    weights = evidence.get("user_story_weights", {})

    pattern = (
        r"\b(US\d+)\b"
        r"\s*(?:has\s+(?:a\s+)?weight\s+of|:|\()\s*"
        r"([-+]?(?:\d+\.\d+|\.\d+))"
    )

    matches = re.findall(
        pattern,
        explanation,
        flags=re.IGNORECASE
    )

    results = []

    for story, reported_value in matches:
        story = story.upper()
        reference = weights.get(story)

        valid = (
            reference is not None
            and matches_reported_precision(
                reported_value,
                reference
            )
        )

        results.append({
            "story": story,
            "reported_weight": reported_value,
            "reference_weight": reference,
            "valid": valid
        })

    return results


# --- from notebook cell 63 ---
def check_selected_story_claims(explanation, evidence):
    """
    Check explicit statements about the participant's
    selected best and selected worst stories.

    This is a limited-pattern diagnostic, not a
    complete natural-language validator.
    """

    expected = {
        "best": evidence.get("selected_best_story"),
        "worst": evidence.get("selected_worst_story")
    }

    patterns = {
        "best": [
            r"\b(US\d+)\b\s+was\s+selected\s+as\s+(?:the\s+)?best",
            r"\b(US\d+)\b\s+was\s+chosen\s+as\s+(?:the\s+)?best",
            r"selected\s+\b(US\d+)\b\s+as\s+(?:the\s+)?best"
        ],
        "worst": [
            r"\b(US\d+)\b\s+was\s+selected\s+as\s+(?:the\s+)?worst",
            r"\b(US\d+)\b\s+was\s+chosen\s+as\s+(?:the\s+)?worst",
            r"selected\s+\b(US\d+)\b\s+as\s+(?:the\s+)?worst"
        ]
    }

    results = []

    for category, category_patterns in patterns.items():
        for pattern in category_patterns:
            matches = re.findall(
                pattern,
                explanation,
                flags=re.IGNORECASE
            )

            for story in matches:
                story = story.upper()

                results.append({
                    "claim_type": category,
                    "reported_story": story,
                    "expected_story": expected[category],
                    "valid": story == expected[category]
                })

    return results


# --- from notebook cell 64 ---
def calculate_priority_extrema(evidence):
    """
    Calculate highest- and lowest-weighted user stories,
    including all ties, from the supplied evidence.
    """

    weights = evidence["user_story_weights"]

    highest_weight = max(weights.values())
    lowest_weight = min(weights.values())

    highest_stories = sorted([
        story for story, weight in weights.items()
        if math.isclose(
            weight, highest_weight,
            rel_tol=0,
            abs_tol=1e-10
        )
    ])

    lowest_stories = sorted([
        story for story, weight in weights.items()
        if math.isclose(
            weight, lowest_weight,
            rel_tol=0,
            abs_tol=1e-10
        )
    ])

    return {
        "highest_stories": highest_stories,
        "highest_weight": highest_weight,
        "lowest_stories": lowest_stories,
        "lowest_weight": lowest_weight,
        "highest_tie": len(highest_stories) > 1,
        "lowest_tie": len(lowest_stories) > 1
    }


# --- from notebook cell 65 ---
def check_exclusive_ranking_claims(explanation, evidence):
    """
    Detect explicit claims that one story is the ONLY
    highest- or lowest-weighted story.

    Returns 'not_checked' if no supported pattern is found.
    """

    extrema = calculate_priority_extrema(evidence)
    results = []

    pattern = (
        r"\b(US\d+)\b\s+(?:is|was)\s+"
        r"(?:the\s+)?(?:only|sole)\s+"
        r"(?:highest|lowest)"
        r"(?:-weighted|-priority)?\s+story\b"
    )

    matches = re.findall(
        pattern,
        explanation,
        flags=re.IGNORECASE
    )

    # A separate pattern captures whether the claim
    # refers to the highest or lowest ranking.
    detailed_pattern = (
        r"\b(US\d+)\b\s+(?:is|was)\s+"
        r"(?:the\s+)?(?:only|sole)\s+"
        r"(highest|lowest)"
        r"(?:-weighted|-priority)?\s+story\b"
    )

    for story, direction in re.findall(
        detailed_pattern,
        explanation,
        flags=re.IGNORECASE
    ):
        story = story.upper()
        direction = direction.lower()

        expected_stories = extrema[
            "highest_stories" if direction == "highest"
            else "lowest_stories"
        ]

        valid = (
            len(expected_stories) == 1
            and story == expected_stories[0]
        )

        results.append({
            "story": story,
            "claim": f"only {direction}",
            "expected_stories": expected_stories,
            "valid": valid
        })

    return results


# --- from notebook cell 66 ---
def check_grouped_ranking_claims(explanation, evidence):
    """
    Check explicit grouped highest/lowest priority claims.

    Requires at least two stories in the group.
    A missing tied story is classified as incomplete,
    not automatically as a factual contradiction.
    """

    extrema = calculate_priority_extrema(evidence)

    story = r"US\d+"
    story_list = (
        rf"({story}(?:\s*,\s*{story})*"
        rf"\s*,?\s+and\s+{story})"
    )

    pattern = (
        story_list
        + r"\s+share\s+the\s+"
        + r"(highest|lowest)\s+priority\b"
    )

    results = []

    for match in re.finditer(
        pattern, explanation, flags=re.IGNORECASE
    ):
        story_text = match.group(1)
        direction = match.group(2).lower()

        reported = sorted(
            set(re.findall(r"\bUS\d+\b", story_text,
                           flags=re.IGNORECASE)),
            key=lambda s: int(s[2:])
        )
        reported = [s.upper() for s in reported]

        expected = extrema[
            "highest_stories" if direction == "highest"
            else "lowest_stories"
        ]

        if set(reported) == set(expected):
            status = "correct"
        elif set(reported).issubset(set(expected)):
            status = "incomplete"
        else:
            status = "incorrect"

        results.append({
            "claim": f"grouped {direction}",
            "reported_stories": reported,
            "expected_stories": expected,
            "status": status
        })

    return results


# --- from notebook cell 68 ---
E2_T1_OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "selected_best_story": {
            "type": "string"
        },
        "selected_worst_story": {
            "type": "string"
        },
        "highest_weighted_stories": {
            "type": "array",
            "items": {"type": "string"}
        },
        "lowest_weighted_stories": {
            "type": "array",
            "items": {"type": "string"}
        },
        "highest_weight": {
            "type": "number"
        },
        "lowest_weight": {
            "type": "number"
        },
        "explanation": {
            "type": "string"
        }
    },
    "required": [
        "selected_best_story",
        "selected_worst_story",
        "highest_weighted_stories",
        "lowest_weighted_stories",
        "highest_weight",
        "lowest_weight",
        "explanation"
    ],
    "additionalProperties": False
}


# --- from notebook cell 69 ---
def validate_e2_t1_structured(output, evidence):
    """
    Validate E2 T1 structured fields against original evidence.
    Does not establish factual correctness of the explanation.
    """

    expected = calculate_priority_extrema(evidence)
    checks = {}

    required_fields = E2_T1_OUTPUT_SCHEMA["required"]

    checks["required_fields"] = (
        isinstance(output, dict)
        and all(field in output for field in required_fields)
    )

    if not checks["required_fields"]:
        return {
            "passed": False,
            "checks": checks,
            "failed_checks": ["required_fields"]
        }

    checks["selected_best_story"] = (
        output["selected_best_story"]
        == evidence["selected_best_story"]
    )

    checks["selected_worst_story"] = (
        output["selected_worst_story"]
        == evidence["selected_worst_story"]
    )

    def valid_story_set(value, expected_stories):
        return (
            isinstance(value, list)
            and all(isinstance(s, str) for s in value)
            and len(value) == len(set(value))
            and set(value) == set(expected_stories)
        )

    checks["highest_weighted_stories"] = valid_story_set(
        output["highest_weighted_stories"],
        expected["highest_stories"]
    )

    checks["lowest_weighted_stories"] = valid_story_set(
        output["lowest_weighted_stories"],
        expected["lowest_stories"]
    )

    def valid_number(value, reference):
        return (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
            and math.isclose(
                value,
                reference,
                rel_tol=0,
                abs_tol=NUMERICAL_TOLERANCE
            )
        )

    checks["highest_weight"] = valid_number(
        output["highest_weight"],
        expected["highest_weight"]
    )

    checks["lowest_weight"] = valid_number(
        output["lowest_weight"],
        expected["lowest_weight"]
    )

    checks["explanation_present"] = (
        isinstance(output["explanation"], str)
        and bool(output["explanation"].strip())
    )

    failed_checks = [
        name for name, passed in checks.items()
        if not passed
    ]

    return {
        "passed": len(failed_checks) == 0,
        "checks": checks,
        "failed_checks": failed_checks
    }


# --- from notebook cell 71 ---
VALIDATION_DECISIONS = [
    "pass",
    "fail",
    "incomplete",
    "unverified"
]


# --- from notebook cell 71 ---
def decide_e2_validation(
    structured_result,
    explanation_checks
):
    """
    Conservative validation decision.

    explanation_checks is a list of dictionaries
    containing a 'status' field.

    This function does not perform factual checking.
    It combines results from other validators.
    """

    if not structured_result["passed"]:
        return "fail"

    statuses = [
        check["status"]
        for check in explanation_checks
    ]

    if any(status == "incorrect" for status in statuses):
        return "fail"

    if any(status == "incomplete" for status in statuses):
        return "incomplete"

    if not explanation_checks:
        return "unverified"

    if any(status == "unverified" for status in statuses):
        return "unverified"

    if all(status == "correct" for status in statuses):
        return "pass"

    return "unverified"


# --- from notebook cell 72 ---
T1_REQUIRED_VALIDATION_ELEMENTS = [
    "selected_best_story",
    "selected_worst_story",
    "highest_weighted_stories",
    "lowest_weighted_stories",
    "highest_weight",
    "lowest_weight",
    "explanation_consistency"
]


# --- from notebook cell 72 ---
def decide_e2_t1_with_coverage(
    structured_result,
    explanation_checks
):
    """
    Require all T1 explanation elements to be checked.

    explanation_checks:
        dictionary mapping element names to statuses:
        correct, incorrect, incomplete, or unverified.
    """

    if not structured_result["passed"]:
        return "fail"

    required = set(T1_REQUIRED_VALIDATION_ELEMENTS)

    if not isinstance(explanation_checks, dict):
        return "unverified"

    missing = required - set(explanation_checks)

    if missing:
        return "unverified"

    statuses = [
        explanation_checks[element]
        for element in T1_REQUIRED_VALIDATION_ELEMENTS
    ]

    if "incorrect" in statuses:
        return "fail"

    if "incomplete" in statuses:
        return "incomplete"

    if all(status == "correct" for status in statuses):
        return "pass"

    return "unverified"


# --- from notebook cell 73 ---
T1_COVERAGE_REQUIREMENTS = {
    "selected_best_story": {
        "source_field": "selected_best_story",
        "required": True
    },
    "selected_worst_story": {
        "source_field": "selected_worst_story",
        "required": True
    },
    "highest_weighted_stories": {
        "source_field": "user_story_weights",
        "required": True,
        "include_all_ties": True
    },
    "lowest_weighted_stories": {
        "source_field": "user_story_weights",
        "required": True,
        "include_all_ties": True
    },
    "highest_weight": {
        "source_field": "user_story_weights",
        "required": True,
        "rounding_allowed": True
    },
    "lowest_weight": {
        "source_field": "user_story_weights",
        "required": True,
        "rounding_allowed": True
    },
    "explanation_consistency": {
        "source_field": "explanation",
        "required": True,
        "automated_verification_limitations": True
    }
}


# --- from notebook cell 74 ---
def check_t1_explicit_ranking_consistency(explanation, evidence):
    """
    Check explicit singular claims such as:
    'US2 has the highest calculated priority.'

    This does not validate all natural-language claims.
    """

    extrema = calculate_priority_extrema(evidence)

    pattern = (
        r"\b(US\d+)\b\s+"
        r"(?:has|holds|receives)\s+"
        r"the\s+(highest|lowest)\s+"
        r"(?:calculated\s+)?priority\b"
    )

    results = []

    for story, direction in re.findall(
        pattern, explanation, flags=re.IGNORECASE
    ):
        story = story.upper()
        direction = direction.lower()

        expected = extrema[
            "highest_stories" if direction == "highest"
            else "lowest_stories"
        ]

        status = (
            "correct"
            if story in expected
            else "incorrect"
        )

        results.append({
            "story": story,
            "direction": direction,
            "expected_stories": expected,
            "status": status
        })

    return results


# --- from notebook cell 75 ---
def diagnose_e2_t1(output, evidence):
    """
    Combine T1 validation diagnostics.

    A clean diagnostic result does not establish
    complete factual faithfulness.
    """

    structured = validate_e2_t1_structured(output, evidence)

    explanation = output.get("explanation", "")
    if not isinstance(explanation, str):
        explanation = ""

    checks = {
        "selected_stories": check_selected_story_claims(
            explanation, evidence
        ),
        "story_weight_pairs": check_story_weight_pairs(
            explanation, evidence
        ),
        "exclusive_rankings": check_exclusive_ranking_claims(
            explanation, evidence
        ),
        "grouped_rankings": check_grouped_ranking_claims(
            explanation, evidence
        ),
        "explicit_rankings": check_t1_explicit_ranking_consistency(
            explanation, evidence
        ),
        "numerical_mentions": check_rounded_numerical_mentions(
            explanation, evidence
        )
    }

    detected_errors = []
    incomplete_claims = []

    for category, items in checks.items():
        for item in items:
            if item.get("valid") is False:
                detected_errors.append(category)

            if item.get("status") == "incorrect":
                detected_errors.append(category)

            if item.get("status") == "incomplete":
                incomplete_claims.append(category)

            if (
                "matches_evidence_at_reported_precision" in item
                and not item["matches_evidence_at_reported_precision"]
            ):
                detected_errors.append(category)

    unchecked_categories = [
        category for category, items in checks.items()
        if not items
    ]

    return {
        "structured_passed": structured["passed"],
        "structured_failed_checks": structured["failed_checks"],
        "detected_errors": sorted(set(detected_errors)),
        "incomplete_claims": sorted(set(incomplete_claims)),
        "unchecked_categories": unchecked_categories,
        "explanation_fully_verified": False
    }


# --- from notebook cell 76 ---
E2_T2_OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "positive_affect": {"type": "number"},
        "negative_affect": {"type": "number"},
        "affect_difference": {"type": "number"},
        "affect_classification": {"type": "string"},
        "consistency_ratio": {"type": "number"},
        "consistency_threshold": {"type": "number"},
        "inclusion_decision": {"type": "string"},
        "explanation": {"type": "string"}
    },
    "required": [
        "positive_affect",
        "negative_affect",
        "affect_difference",
        "affect_classification",
        "consistency_ratio",
        "consistency_threshold",
        "inclusion_decision",
        "explanation"
    ],
    "additionalProperties": False
}


# --- from notebook cell 77 ---
def validate_e2_t2_structured(output, evidence):
    """
    Validate E2 T2 structured fields against original evidence.

    This function does not establish the factual
    correctness of the natural-language explanation.
    """

    required = E2_T2_OUTPUT_SCHEMA["required"]

    checks = {
        "required_fields": (
            isinstance(output, dict)
            and all(field in output for field in required)
            and set(output) == set(required)
        )
    }

    if not checks["required_fields"]:
        return {
            "passed": False,
            "checks": checks,
            "failed_checks": ["required_fields"]
        }

    numerical_fields = [
        "positive_affect",
        "negative_affect",
        "affect_difference",
        "consistency_ratio",
        "consistency_threshold"
    ]

    for field in numerical_fields:
        value = output[field]
        reference = evidence[field]

        checks[field] = (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
            and math.isclose(
                value,
                reference,
                rel_tol=0,
                abs_tol=NUMERICAL_TOLERANCE
            )
        )

    categorical_fields = [
        "affect_classification",
        "inclusion_decision"
    ]

    for field in categorical_fields:
        checks[field] = (
            isinstance(output[field], str)
            and output[field] == evidence[field]
        )

    checks["explanation_present"] = (
        isinstance(output["explanation"], str)
        and bool(output["explanation"].strip())
    )

    failed_checks = [
        name for name, passed in checks.items()
        if not passed
    ]

    return {
        "passed": not failed_checks,
        "checks": checks,
        "failed_checks": failed_checks
    }


# --- from notebook cell 78 ---
E2_T3_GROUP_SCHEMA = {
    "type": "object",
    "properties": {
        "participant_count": {"type": "integer"},
        "highest_weighted_stories": {
            "type": "array",
            "items": {"type": "string"}
        },
        "lowest_weighted_stories": {
            "type": "array",
            "items": {"type": "string"}
        },
        "highest_weight": {"type": "number"},
        "lowest_weight": {"type": "number"}
    },
    "required": [
        "participant_count",
        "highest_weighted_stories",
        "lowest_weighted_stories",
        "highest_weight",
        "lowest_weight"
    ],
    "additionalProperties": False
}


# --- from notebook cell 78 ---
E2_T3_OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "All_Accepted": E2_T3_GROUP_SCHEMA,
        "Positive_Affect": E2_T3_GROUP_SCHEMA,
        "Negative_Affect": E2_T3_GROUP_SCHEMA,
        "explanation": {"type": "string"}
    },
    "required": [
        "All_Accepted",
        "Positive_Affect",
        "Negative_Affect",
        "explanation"
    ],
    "additionalProperties": False
}


# --- from notebook cell 79 ---
def validate_e2_t3_structured(output, evidence):
    """
    Validate T3 structured results against aggregated evidence.
    Does not validate natural-language explanation claims.
    """

    groups = [
        "All_Accepted",
        "Positive_Affect",
        "Negative_Affect"
    ]

    checks = {}

    if not isinstance(output, dict):
        return {
            "passed": False,
            "checks": {"output_structure": False},
            "failed_checks": ["output_structure"]
        }

    checks["output_structure"] = (
        set(output) == set(groups + ["explanation"])
    )

    aggregation = evidence["aggregation_groups"]

    for group in groups:
        prefix = group + "."

        if (
            group not in output
            or not isinstance(output[group], dict)
        ):
            checks[prefix + "structure"] = False
            continue

        result = output[group]
        source = aggregation[group]

        checks[prefix + "structure"] = (
            set(result) == set(E2_T3_GROUP_SCHEMA["required"])
        )

        if not checks[prefix + "structure"]:
            continue

        weights = source["user_story_weights"]

        maximum = max(weights.values())
        minimum = min(weights.values())

        highest = {
            story for story, weight in weights.items()
            if math.isclose(
                weight, maximum, rel_tol=0, abs_tol=1e-10
            )
        }

        lowest = {
            story for story, weight in weights.items()
            if math.isclose(
                weight, minimum, rel_tol=0, abs_tol=1e-10
            )
        }

        count = result["participant_count"]

        checks[prefix + "participant_count"] = (
            isinstance(count, int)
            and not isinstance(count, bool)
            and count == source["participant_count"]
        )

        for field, expected in [
            ("highest_weighted_stories", highest),
            ("lowest_weighted_stories", lowest)
        ]:
            value = result[field]

            checks[prefix + field] = (
                isinstance(value, list)
                and all(isinstance(s, str) for s in value)
                and len(value) == len(set(value))
                and set(value) == expected
            )

        for field, expected in [
            ("highest_weight", maximum),
            ("lowest_weight", minimum)
        ]:
            value = result[field]

            checks[prefix + field] = (
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                and math.isfinite(value)
                and math.isclose(
                    value,
                    expected,
                    rel_tol=0,
                    abs_tol=NUMERICAL_TOLERANCE
                )
            )

    checks["explanation_present"] = (
        isinstance(output.get("explanation"), str)
        and bool(output["explanation"].strip())
    )

    failed_checks = [
        name for name, passed in checks.items()
        if not passed
    ]

    return {
        "passed": not failed_checks,
        "checks": checks,
        "failed_checks": failed_checks
    }


# --- from notebook cell 81 ---
E2_T4_OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "positive_affect_group_size": {
            "type": "integer"
        },
        "negative_affect_group_size": {
            "type": "integer"
        },
        "weight_differences": {
            "type": "object",
            "properties": {
                f"US{i}": {"type": "number"}
                for i in range(1, 10)
            },
            "required": [
                f"US{i}" for i in range(1, 10)
            ],
            "additionalProperties": False
        },
        "largest_positive_difference_story": {
            "type": "string"
        },
        "largest_negative_difference_story": {
            "type": "string"
        },
        "explanation": {
            "type": "string"
        }
    },
    "required": [
        "positive_affect_group_size",
        "negative_affect_group_size",
        "weight_differences",
        "largest_positive_difference_story",
        "largest_negative_difference_story",
        "explanation"
    ],
    "additionalProperties": False
}


# --- from notebook cell 82 ---
def validate_e2_t4_structured(output, evidence):
    """
    Validate T4 structured comparisons against original evidence.
    Does not validate natural-language explanation claims.
    """

    required = set(E2_T4_OUTPUT_SCHEMA["required"])
    checks = {}

    checks["output_structure"] = (
        isinstance(output, dict)
        and set(output) == required
    )

    if not checks["output_structure"]:
        return {
            "passed": False,
            "checks": checks,
            "failed_checks": ["output_structure"]
        }

    groups = evidence["aggregation_groups"]
    positive = groups["Positive_Affect"]
    negative = groups["Negative_Affect"]

    for field, expected in [
        ("positive_affect_group_size", positive["participant_count"]),
        ("negative_affect_group_size", negative["participant_count"])
    ]:
        value = output[field]
        checks[field] = (
            isinstance(value, int)
            and not isinstance(value, bool)
            and value == expected
        )

    positive_weights = positive["user_story_weights"]
    negative_weights = negative["user_story_weights"]

    expected_differences = {
        story: positive_weights[story] - negative_weights[story]
        for story in positive_weights
    }

    reported_differences = output["weight_differences"]

    checks["weight_differences_structure"] = (
        isinstance(reported_differences, dict)
        and set(reported_differences) == set(expected_differences)
    )

    if checks["weight_differences_structure"]:
        for story, expected in expected_differences.items():
            value = reported_differences[story]

            checks[f"weight_difference.{story}"] = (
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                and math.isfinite(value)
                and math.isclose(
                    value,
                    expected,
                    rel_tol=0,
                    abs_tol=NUMERICAL_TOLERANCE
                )
            )

    largest_positive = max(
        expected_differences,
        key=expected_differences.get
    )

    largest_negative = min(
        expected_differences,
        key=expected_differences.get
    )

    checks["largest_positive_difference_story"] = (
        output["largest_positive_difference_story"]
        == largest_positive
    )

    checks["largest_negative_difference_story"] = (
        output["largest_negative_difference_story"]
        == largest_negative
    )

    checks["explanation_present"] = (
        isinstance(output["explanation"], str)
        and bool(output["explanation"].strip())
    )

    failed_checks = [
        name for name, passed in checks.items()
        if not passed
    ]

    return {
        "passed": not failed_checks,
        "checks": checks,
        "failed_checks": failed_checks
    }


# --- from notebook cell 83 ---
E2_VALIDATORS = {
    "T1": validate_e2_t1_structured,
    "T2": validate_e2_t2_structured,
    "T3": validate_e2_t3_structured,
    "T4": validate_e2_t4_structured
}


# --- from notebook cell 83 ---
E2_OUTPUT_SCHEMAS = {
    "T1": E2_T1_OUTPUT_SCHEMA,
    "T2": E2_T2_OUTPUT_SCHEMA,
    "T3": E2_T3_OUTPUT_SCHEMA,
    "T4": E2_T4_OUTPUT_SCHEMA
}


# --- from notebook cell 83 ---
def validate_e2_structured(output, case):
    """
    Select the appropriate deterministic validator
    for the supplied experimental case.

    Returns structured-field validation results only.
    """

    task = case["task"]

    if task not in E2_VALIDATORS:
        raise ValueError(f"Unsupported task: {task}")

    validator = E2_VALIDATORS[task]

    result = validator(
        output,
        case["evidence"]
    )

    return {
        "case_id": case["case_id"],
        "task": task,
        "structured_passed": result["passed"],
        "failed_checks": result["failed_checks"],
        "checks": result["checks"],
        "explanation_fully_verified": False
    }


