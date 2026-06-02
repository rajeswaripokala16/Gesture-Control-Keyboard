import keyboard

# Define a function to execute when 'a' key is pressed
def on_a():
    print("You pressed 'a'")
    keyboard.write("Hello from keyboard module!\n")

# Bind the 'a' key to the on_a function
keyboard.add_hotkey('a', on_a)

print("Press 'esc' to exit the program")

# Wait until 'esc' key is pressed to terminate the program
keyboard.wait('esc')
