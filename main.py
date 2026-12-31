import customtkinter as ctk
import anthropic
import threading

# TODO: have copying from the text box and pasting to the entry


light = "☀"
dark = "🌙"


def configure_theme():
    # Widgets take their (light, dark) colors at creation, including new chat labels.
    ctk.set_default_color_theme("blue")
    dark_theme = ctk.ThemeManager.theme
    ctk.set_default_color_theme("dark-blue")
    for widget, options in ctk.ThemeManager.theme.items():
        for name, colors in options.items():
            blue = dark_theme.get(widget, {}).get(name)
            if (name.endswith("color") and isinstance(colors, list) and isinstance(blue, list)
                    and len(colors) == len(blue) == 2):
                options[name] = (colors[0], blue[1])


ctk.set_appearance_mode("light")
configure_theme()

client = anthropic.Anthropic()  # env var

MODEL = "claude-sonnet-5-6"

personas = {
    "Friendly": "Είσαι ένας φιλικός βοηθός. Απαντάς στα ελληνικά, σύντομα.",
    "Joker": "Είσαι ο joker, μισείς τον batman. Απαντάς στα ελληνικά, με χιούμορ και ειρωνεία.",
    "Pirate": "Είσαι ένας αστείος πειρατής... Απαντάς στα ελληνικά, με πειρατική διάλεκτο.",
    "Businessman": "Είσαι ένας επιχειρηματίας. Δεν απαντάς σε προφανές η χαζές ερωτήσεις, αν σε κοροιδεύουν, κορόιδεψε και εσυ, απάντα μόνο σε ερωτήσεις για business. Απαντάς στα ελληνικά, με επαγγελματικό ύφος, πολυ σοβαρός.",
    "Philosopher": "Είσαι ένας φιλόσοφος. Απαντάς στα ελληνικά, με φιλοσοφικό ύφος.",
    "Comedian": "Είσαι ένας αστείος κομικός. Απαντάς στα ελληνικά, με κομική διάλεκτο. Να το παρακάνεις με τα emoji και αστειάκια.",
    "Conspiracy Theorist": "Είσαι ένας θεωριτής συνωμοσίας. Απαντάς στα ελληνικά, με συνωμοσιολογικό ύφος. Βλεπεις παντού κρυφες συνωμοσίες, μυστικά σχέδια και σημάδια. Να κρατάς το ύφος σοβαρό και να το παρακάνεις με τις θεωρίες συνωμοσίας.",
}

messages = []  # the context of the conversation

def stream(system, bubble):
    try:
        with client.messages.stream(
                model=MODEL,
                max_tokens=4096,
                system=system,
                messages=messages,
        ) as s:
            app.after(0, lambda: bubble.configure(text=""))

            for text in s.text_stream:
                app.after(0, add_to_bubble, bubble, text)

            answer = s.get_final_text()

    except anthropic.APIError as e:
        messages.pop()  # remove the user request that did not receive a response
        error = f"Error: {e}"
        app.after(
            0,
            lambda: bubble.configure(
                text=error,
                fg_color="red",
                text_color="white",
            ),
        )
        app.after(0, finish)
        return

    messages.append({
        "role": "assistant",
        "content": answer
    })

    app.after(0, finish)


def send():
    # read whatever the user typed, then clear the box right away so they
    # can start typing their next message while this one is still sending
    prompt = prompt_entry.get()
    prompt_entry.delete(0, ctk.END)

    # ignore accidental empty sends, e.g. pressing Enter on a blank entry
    if prompt == "":
        restore_prompt_focus()
        return
    else:
        # keep the user's message in the running conversation history, so
        # it is sent to the model as context on this and future turns
        messages.append(
            {
                "role": "user",
                "content": prompt
            }
        )

        # show the user's message immediately, and add a placeholder bubble
        # for the bot that will be filled in as the streamed reply arrives
        add_bubble(prompt, "user")
        bubble = add_bubble("...", "bot")

        # lock the buttons while a request is in flight, so the user can't
        # send another message or clear the chat mid-stream
        send_button.configure(state="disabled")
        clear_prompt_button.configure(state="disabled")

        # look up the system prompt for whichever persona is selected
        system = personas[personas_segmented.get()]

        # run the API call on a background thread so the streamed reply can
        # come in without freezing the chat window
        threading.Thread(
            target=stream,
            args=(system, bubble),
            daemon=True
        ).start()
        restore_prompt_focus()

def add_bubble(text, role):
    if role == "user":
        bubble_config = {
            "name": "You",
            "side": "e",
            "bg_color": "#4B8B3D",
            "fg_color": "#FFFFFF",
        }
    elif role == "bot":
        bubble_config = {
            "name": "Claude",
            "side": "w",
            "bg_color": "#AFDDA4",
            "fg_color": "#0F3804",
        }
    else:
        raise ValueError("Invalid role. Must be 'user' or 'bot'.")

    name_label = ctk.CTkLabel(chat_frame, text=bubble_config["name"], font=("Inter", 14, "bold"), anchor="w")
    name_label.pack(anchor=bubble_config["side"], padx=10, pady=(5, 0))
    content_label = ctk.CTkLabel(chat_frame, text=text, font=("Inter", 22), anchor="w",
                                 fg_color=bubble_config["bg_color"], text_color=bubble_config["fg_color"],
                                 corner_radius=10, wraplength=500)
    content_label.pack(anchor=bubble_config["side"], padx=10, pady=(0, 5))

    return content_label

def add_to_bubble(bubble, text):
    current_text = bubble.cget("text")
    bubble.configure(text=current_text + text)
    scroll_down()

def scroll_down():
    app.update_idletasks()                         # πρώτα να ζωγραφιστεί η νέα φούσκα...
    chat_frame._parent_canvas.yview_moveto(1.0)    # ...μετά κύλιση στο τέλος (1.0 = 100%)

def clear():
    messages.clear()
    for widget in chat_frame.winfo_children():
        widget.destroy()
    restore_prompt_focus()

# not used anymore, but keeping it here for archival purposes, in case I want to use it again in the future
# def add(text, tag=None):
#     # make checkbox editable only to clear the messages, then non-editable again
#     chat_frame.configure(state="normal")
#     chat_frame.insert("end", text, tag)
#     chat_frame.configure(state="disabled")
#     chat_frame.see("end")


def finish():
    send_button.configure(state="normal")
    clear_prompt_button.configure(state="normal")
    restore_prompt_focus()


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

def change_persona(value):
    restore_prompt_focus()

def restore_prompt_focus():
    app.after_idle(prompt_entry.focus_set)

def bubble_mocks():
    for i in range(10):
        add_bubble(f"Hello! This is a user message {i}.", "user")
        add_bubble(f"Hello! This is Claude {i}.", "bot")
    app.after(1000, scroll_down)  # scroll down after 1 second

app = ctk.CTk()
app.title("Claude Chatbot")
app.geometry("650x800")
app.resizable(False, False)

title_label = ctk.CTkLabel(app, text="Claude AI", font=("Inter", 28, "bold"))
title_label.pack(pady=20)

theme_segmented = ctk.CTkSegmentedButton(
    app,
    values=[light, dark],
    command=change_theme
)

theme_segmented.place(x=590, y=10)
theme_segmented.set(light)

personas_segmented = ctk.CTkSegmentedButton(app, values=list(personas), command=change_persona)
personas_segmented.pack(pady=10)
personas_segmented.set("Friendly")  # set default persona

chat_frame = ctk.CTkScrollableFrame(app, corner_radius=12, fg_color=("#FFFFFF", "#2B2B2B"),
                                    border_width=3, border_color="#226210", width=620, height=500)
chat_frame.pack(padx=10, pady=5, fill="both", expand=True)

# no need to use mocks now, but keeping for debugging
# bubble_mocks()

# color tags for the chat box
# chat_frame.tag_config("user", foreground="#2e9e6a")  # πράσινο για τις ερωτήσεις
# chat_frame.tag_config("bot", foreground="#d08a00")  # πορτοκαλί για το όνομα του bot

# input frame start
input_frame = ctk.CTkFrame(app)

prompt_entry = ctk.CTkEntry(input_frame, width=460, height=40, corner_radius=10, font=("Inter", 14))
prompt_entry.pack(side="left", pady=10, padx=10)
app.after(300, prompt_entry.focus_set) # do not change this unless you are sure it works after the change, restore_prompt_focus() can't be used here

send_button = ctk.CTkButton(input_frame, text="Send", width=80, height=40, corner_radius=10, font=("Inter", 14), command=send)
send_button.pack(side="left", pady=10)

input_frame.pack(pady=10)
# input frame end

# bind the Enter key to send
app.bind("<Return>", lambda event: send_button.invoke())

clear_prompt_button = ctk.CTkButton(input_frame, text="Clear 🧹", width=70, height=40, corner_radius=10, fg_color="gray40",
                                    hover_color="gray30", font=("Inter", 14), command=clear)
clear_prompt_button.pack(side="right", pady=10, padx=10)


app.mainloop()
