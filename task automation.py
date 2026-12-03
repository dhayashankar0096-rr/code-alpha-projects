
import os
import shutil

# STEP 1: Create folders
source_folder = "Source"
destination_folder = "Destination"

os.makedirs(source_folder, exist_ok=True)
os.makedirs(destination_folder, exist_ok=True)

print("Folders created successfully!")

# STEP 2: Create sample JPG files
sample_files = [
    "photo1.jpg",
    "photo2.jpg",
    "photo3.jpg",
    "document.txt",
    "image.png"
]

for filename in sample_files:
    path = os.path.join(source_folder, filename)

    if not os.path.exists(path):
        with open(path, "w") as file:
            file.write("Sample test file")

print("\nSample files created!")

# STEP 3: Display source files
print("\nSource Folder Files:")
for filename in os.listdir(source_folder):
    print(filename)

# STEP 4: Move JPG files
moved_count = 0

for filename in os.listdir(source_folder):

    if filename.lower().endswith(".jpg"):

        source_path = os.path.join(source_folder, filename)
        destination_path = os.path.join(destination_folder, filename)

        if os.path.isfile(source_path):

            if not os.path.exists(destination_path):

                shutil.move(source_path, destination_path)

                print("\nMoved successfully:", filename)
                moved_count += 1

            else:
                print("\nAlready exists:", filename)

# STEP 5: Display final report
print("\n========== FINAL REPORT ==========")

print("Total files moved:", moved_count)

print("\nDestination Folder:")
for filename in os.listdir(destination_folder):
    print(filename)

print("\nRemaining files in Source Folder:")
for filename in os.listdir(source_folder):
    print(filename)

print("\nAutomation Completed Successfully!")
