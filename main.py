import customtkinter as ctk
import anthropic
import threading

# TODO: handle the case when the user clicks a segmented or button and the entry permanently loses focus
# TODO: have copying from the text box and pasting to the entry
# TODO: make sure that the send function has comments where the stuff actually happens, not just the steps


light = "☀"
dark = "🌙"

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")

client = anthropic.Anthropic()  # env var

MODEL = "claude-sonnet-5-5"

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
    # do not autocomplete this function, I want to think about it on my own
    # 1. get the prompt from the entry
    # 2. clear the entry
    # 3. check if the prompt is empty, if so, return
    # 4. append the user message to the messages list
    # 5. create user bubble
    # 6. create bot bubble with "..." text
    # 7. disable the send button and clear prompt button
    # 8. start a new thread to stream the response using system and buble args

    # get the prompt from the entry
    prompt = prompt_entry.get()
    # clear the entry
    prompt_entry.delete(0, ctk.END)  # clear the entry after getting the prompt

    # check if prompt is empty and if yes return
    if prompt == "":
        return
    else:
        # append the user message to the messages list
        messages.append(
            {
                "role": "user",
                "content": prompt
            }
        )

        # Create both user and bot bubbles
        add_bubble(prompt, "user")
        bubble = add_bubble("...", "bot")

        # disable send button and clear prompt button
        send_button.configure(state="disabled")
        clear_prompt_button.configure(state="disabled")

        # Start a new thread to stream the response
        system = personas[personas_segmented.get()]

        threading.Thread(
            target=stream,
            args=(system, bubble),
            daemon=True
        ).start()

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
    prompt_entry.focus_set()


def change_theme(value):
    if value == dark:
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
    elif value == light:
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("dark-blue")
    else:
        # Handle unexpected values, like how can they even exist
        print(f"Unexpected value: {value}")
        # crash program
        raise ValueError("Unexpected theme value")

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

personas_segmented = ctk.CTkSegmentedButton(app, values=list(personas))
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
app.after(300, prompt_entry.focus_set)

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
