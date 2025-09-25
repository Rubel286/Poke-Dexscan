Modern Pokédex - A Pokémon Image Classifier
This project is an interactive web application that uses a custom-built Support Vector Machine (SVM) to identify Pokémon from an uploaded image. It's a modern take on the classic Pokédex, providing details about the identified Pokémon.

Features
Image Classification: Identifies Bulbasaur, Charmander, and Pikachu using a machine learning model.

Interactive UI: A user-friendly web interface built with Streamlit.

Dynamic Pokédex: Displays the Pokémon's image, description, type, location, and evolutions upon identification.

Clean Project Structure: Code is organized into separate files for data, model training, and the web application.

How to Set Up and Run
Follow these steps to get the project running on your local machine.

1. Prerequisites
Python 3.8+

pip (Python package installer)

2. Setup Your Project
Clone or Download: Get the project files onto your local machine.

Create Dataset Folder: Inside the main project directory, create a folder named dataset.

Add Your Data:

Place your folder of Pokémon images inside dataset and name it Images.

Place your train.csv file directly inside the dataset folder.

Your folder structure should look like this:

your-project-folder/
├── dataset/
│   ├── Images/
│   │   ├── 1.jpg
│   │   ├── 2.jpg
│   │   └── ...
│   └── train.csv
├── app.py
├── pokedex_data.py
├── train_model.py
├── requirements.txt
└── README.md

Install Dependencies: Open your terminal in the project directory and run:

pip install -r requirements.txt

3. Train the Model
Before running the app for the first time, you need to train the SVM model. Run the training script from your terminal:

python train_model.py

This will create a pokemon_classifier.pkl file in your project directory. You only need to do this once.

4. Run the Web App
Once the model is trained, you can start the Pokédex application:

streamlit run app.py

Your web browser will automatically open with the application running. Now you can upload images and see the Pokédex in action!