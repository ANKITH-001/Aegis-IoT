import pyttsx3

# 1. Initialize the voice engine
engine = pyttsx3.init()

# 2. The message you want to hear
message = "System online. Earbuds connected. Ready for the hackathon lets winner it yasasiv you can do it!"

print("Talking now...")
engine.say(message)

# 3. This line makes it actually speak
engine.runAndWait()

print("Did you hear that?")