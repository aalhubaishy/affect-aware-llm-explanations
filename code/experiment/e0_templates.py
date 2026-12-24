"""E0 deterministic template baseline.

Extracted verbatim from the original Colab notebook
(archive/LLM_Explanation_Experiment_Colab.ipynb, cells 24-30);
only the final definition of each function is kept.
"""

import math

# --- from notebook cell 25 ---
def generate_e0_t1(case):
    evidence = case["evidence"]
    weights = evidence["user_story_weights"]

    maximum = max(weights.values())
    minimum = min(weights.values())

    highest = [
        story for story, weight in weights.items()
        if math.isclose(
            weight, maximum,
            rel_tol=0,
            abs_tol=1e-8
        )
    ]

    lowest = [
        story for story, weight in weights.items()
        if math.isclose(
            weight, minimum,
            rel_tol=0,
            abs_tol=1e-8
        )
    ]

    best = evidence["selected_best_story"]
    worst = evidence["selected_worst_story"]

    highest_verb = "has" if len(highest) == 1 else "have"
    lowest_verb = "has" if len(lowest) == 1 else "have"

    highest_text = format_stories(highest)
    lowest_text = format_stories(lowest)

    explanation = (
        f"Participant {case['participant_id']} selected "
        f"{best} as the best user story and {worst} "
        f"as the worst user story. "
        f"The calculated BWM weights indicate that "
        f"{highest_text} {highest_verb} the highest "
        f"weight ({maximum:.4f}), while "
        f"{lowest_text} {lowest_verb} the lowest "
        f"weight ({minimum:.4f}). "
    )

    if len(highest) > 1:
        explanation += (
            "The highest-weighted user stories "
            "are tied in the calculated results. "
        )

    if len(lowest) > 1:
        explanation += (
            "The lowest-weighted user stories "
            "are also tied. "
        )

    explanation += (
        "The selected best and worst stories reflect "
        "the participant's original judgments, "
        "whereas the calculated weights represent "
        "the resulting prioritization."
    )

    return explanation


# --- from notebook cell 25 ---
def format_stories(stories):
    """Format a list of user stories naturally."""
    if len(stories) == 1:
        return stories[0]
    if len(stories) == 2:
        return f"{stories[0]} and {stories[1]}"
    return ", ".join(stories[:-1]) + f", and {stories[-1]}"


# --- from notebook cell 27 ---
def generate_e0_t2(case):
    evidence = case["evidence"]

    participant = case["participant_id"]

    positive = evidence["positive_affect"]
    negative = evidence["negative_affect"]
    difference = evidence["affect_difference"]
    classification = evidence["affect_classification"]

    ratio = evidence["consistency_ratio"]
    threshold = evidence["consistency_threshold"]
    decision = evidence["inclusion_decision"]

    if ratio <= threshold:
        consistency_text = (
            "does not exceed the consistency threshold"
        )
    else:
        consistency_text = (
            "exceeds the consistency threshold"
        )

    if decision == "Include":
        decision_text = (
            "The participant was included in the "
            "aggregated prioritization analysis."
        )
    else:
        decision_text = (
            "The participant was excluded from the "
            "aggregated prioritization analysis."
        )

    explanation = (
        f"Participant {participant} recorded a positive "
        f"affect score of {positive:g} and a negative "
        f"affect score of {negative:g}, resulting in "
        f"an affect difference of {difference:+g}. "
        f"The recorded affect classification is "
        f"{classification}. "
        f"The BWM consistency ratio is {ratio:.4f}, "
        f"which {consistency_text} of {threshold:.4f}. "
        f"{decision_text} "
        f"The inclusion decision is based on BWM "
        f"consistency rather than affect classification."
    )

    return explanation


# --- from notebook cell 29 ---
def generate_e0_t3(case):
    groups = case["evidence"]["aggregation_groups"]

    group_labels = {
        "All_Accepted": "all accepted participants",
        "Positive_Affect": "positive-affect participants",
        "Negative_Affect": "negative-affect participants"
    }

    paragraphs = []

    for group_name in [
        "All_Accepted",
        "Positive_Affect",
        "Negative_Affect"
    ]:
        group = groups[group_name]
        weights = group["user_story_weights"]
        count = group["participant_count"]

        highest = max(weights.values())
        lowest = min(weights.values())

        highest_stories = [
            story for story, value in weights.items()
            if math.isclose(
                value, highest,
                rel_tol=0,
                abs_tol=1e-8
            )
        ]

        lowest_stories = [
            story for story, value in weights.items()
            if math.isclose(
                value, lowest,
                rel_tol=0,
                abs_tol=1e-8
            )
        ]

        highest_verb = (
            "has" if len(highest_stories) == 1 else "have"
        )
        lowest_verb = (
            "has" if len(lowest_stories) == 1 else "have"
        )

        paragraph = (
            f"The group of {group_labels[group_name]} "
            f"contains {count} participants. "
            f"Based on the aggregated BWM weights, "
            f"{format_stories(highest_stories)} "
            f"{highest_verb} the highest priority "
            f"weight ({highest:.4f}), while "
            f"{format_stories(lowest_stories)} "
            f"{lowest_verb} the lowest priority "
            f"weight ({lowest:.4f})."
        )

        paragraphs.append(paragraph)

    return "\n\n".join(paragraphs)


# --- from notebook cell 30 ---
def generate_e0_t4(case):
    groups = case["evidence"]["aggregation_groups"]

    positive_group = groups["Positive_Affect"]
    negative_group = groups["Negative_Affect"]

    positive = positive_group["user_story_weights"]
    negative = negative_group["user_story_weights"]

    differences = {
        story: positive[story] - negative[story]
        for story in [f"US{i}" for i in range(1, 10)]
    }

    largest_positive = max(
        differences,
        key=differences.get
    )

    largest_negative = min(
        differences,
        key=differences.get
    )

    comparison_lines = []

    for story, difference in differences.items():
        if difference > 0:
            direction = "higher in the positive-affect group"
        elif difference < 0:
            direction = "higher in the negative-affect group"
        else:
            direction = "equal in both groups"

        comparison_lines.append(
            f"{story}: difference = {difference:+.4f} "
            f"({direction})."
        )

    explanation = (
        f"The comparison includes "
        f"{positive_group['participant_count']} "
        f"positive-affect participants and "
        f"{negative_group['participant_count']} "
        f"negative-affect participants. "
        f"Differences are calculated as the "
        f"positive-affect group weight minus the "
        f"negative-affect group weight.\n\n"
        + "\n".join(comparison_lines)
        + "\n\n"
        + f"The largest positive difference occurs "
        f"for {largest_positive} "
        f"({differences[largest_positive]:+.4f}), "
        f"while the largest negative difference "
        f"occurs for {largest_negative} "
        f"({differences[largest_negative]:+.4f}). "
        f"These are descriptive group differences "
        f"and do not establish that affect caused "
        f"the differences in prioritization."
    )

    return explanation


