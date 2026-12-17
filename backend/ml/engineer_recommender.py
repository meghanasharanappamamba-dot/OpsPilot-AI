def calculate_engineer_score(

    relevant_resolutions: int,

    active_incidents: int,

    use_experience: bool = True

):

    experience_score = (
        relevant_resolutions
        / (relevant_resolutions + 2)
    )


    workload_score = (
        1 / (1 + active_incidents)
    )


    if use_experience:

        final_score = 100 * (

            0.7 * experience_score

            + 0.3 * workload_score

        )

    else:

        final_score = 100 * workload_score


    return round(final_score, 2)


if __name__ == "__main__":

    examples = [

        ("Engineer A", 8, 1),

        ("Engineer B", 3, 2),

        ("Engineer C", 1, 3)

    ]


    for name, resolved, active in examples:

        score = calculate_engineer_score(
            resolved,
            active
        )

        print(
            f"{name}: {score}/100"
        )