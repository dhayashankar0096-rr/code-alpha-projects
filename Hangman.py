import random

# Step 1: Create word list
words = ["apple", "tiger", "house", "water", "chair"]

# Select random word
secret_word = random.choice(words)

# Step 2: Initialize variables
guessed_letters = []
wrong_guesses = 0
max_attempts = 6

print("Welcome to Hangman!")
print("Maximum attempts:", max_attempts)