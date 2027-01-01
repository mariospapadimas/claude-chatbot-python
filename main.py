def change_theme(value):
    if value == dark:
        ctk.set_appearance_mode("dark")
    elif value == light:
        ctk.set_appearance_mode("light")
    else:
        # Handle unexpected values, like how can they even exist
        print(f"Unexpected value: {value}")
        # crash program
        raise ValueError("Unexpected theme value")

    restore_prompt_focus()