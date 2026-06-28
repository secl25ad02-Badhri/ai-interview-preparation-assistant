import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv
import os
import pyttsx3
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

# Load Environment Variables
load_dotenv()

genai.configure(
    api_key=os.getenv("GOOGLE_API_KEY")
)

# Gemini Model
model = genai.GenerativeModel(
    "gemini-2.5-flash"
)

# Text-to-Speech Engine
engine = pyttsx3.init()

# Page Title
st.title("🎯 AI Interview Preparation Assistant")

st.write(
    "Prepare for interviews using Gemini AI."
)

# Session States
if "history" not in st.session_state:
    st.session_state.history = []

if "mock_question" not in st.session_state:
    st.session_state.mock_question = ""

if "mock_answer" not in st.session_state:
    st.session_state.mock_answer = ""

# Role Selection
role = st.selectbox(
    "Select Job Role",
    [
        "Python Developer",
        "Data Analyst",
        "AI Engineer",
        "Machine Learning Engineer",
        "Data Scientist",
        "Java Developer",
        "Frontend Developer"
    ]
)

# Difficulty Selection
difficulty = st.selectbox(
    "Select Difficulty",
    [
        "Easy",
        "Medium",
        "Hard"
    ]
)

# Question Type
question_type = st.radio(
    "Choose Question Type",
    [
        "Interview Questions",
        "MCQs",
        "Coding Questions"
    ]
)

# Generate Questions
if st.button("Generate"):

    with st.spinner("Generating..."):

        if question_type == "Interview Questions":

            prompt = f"""
            Generate 10 {difficulty}
            interview questions with answers
            for a {role}.
            """

        elif question_type == "MCQs":

            prompt = f"""
            Generate 10 {difficulty}
            multiple choice questions with answers
            for a {role}.
            """

        else:

            prompt = f"""
            Generate 5 {difficulty}
            coding interview questions with solutions
            for a {role}.
            """

        response = model.generate_content(
            prompt
        )

        generated_text = response.text

        st.subheader("Generated Content")
        st.write(generated_text)

        # Save History
        st.session_state.history.append(
            {
                "Role": role,
                "Difficulty": difficulty,
                "Type": question_type
            }
        )

        # Create PDF
        doc = SimpleDocTemplate(
            "Interview_Questions.pdf"
        )

        styles = getSampleStyleSheet()

        elements = [
            Paragraph(
                generated_text.replace(
                    "\n",
                    "<br/>"
                ),
                styles["Normal"]
            )
        ]

        doc.build(elements)

        with open(
            "Interview_Questions.pdf",
            "rb"
        ) as file:

            st.download_button(
                "📄 Download PDF",
                file,
                file_name="Interview_Questions.pdf"
            )

# History
if st.session_state.history:

    st.subheader("📜 Interview History")

    st.dataframe(
        st.session_state.history
    )

# Evaluate User Answer
st.header("📝 Evaluate Your Answer")

user_question = st.text_input(
    "Enter an Interview Question"
)

user_answer = st.text_area(
    "Write Your Answer"
)

if st.button("Evaluate Answer"):

    if user_question and user_answer:

        with st.spinner("Evaluating..."):

            prompt = f"""
            Interview Question:
            {user_question}

            Candidate Answer:
            {user_answer}

            Evaluate the answer.

            Give:
            1. Score out of 10
            2. Strengths
            3. Improvements
            4. Ideal Answer
            """

            response = model.generate_content(
                prompt
            )

            st.subheader("AI Evaluation")
            st.write(response.text)

# Mock Interview Mode
st.header("🎭 Mock Interview Mode")

if st.button("Start Mock Interview"):

    prompt = f"""
    Ask one {difficulty}
    interview question
    for a {role}.

    Give only the question.
    """

    response = model.generate_content(
        prompt
    )

    st.session_state.mock_question = (
        response.text
    )

    # Voice Output
    engine.say(
        st.session_state.mock_question
    )
    engine.runAndWait()

# Show Question
if st.session_state.mock_question:

    st.subheader("Question")

    st.write(
        st.session_state.mock_question
    )

    st.session_state.mock_answer = st.text_area(
        "Your Answer"
    )

    if st.button("Submit Answer"):

        with st.spinner(
            "Evaluating Interview..."
        ):

            prompt = f"""
            Interview Question:
            {st.session_state.mock_question}

            Candidate Answer:
            {st.session_state.mock_answer}

            Evaluate the answer and provide:

            Technical Knowledge score out of 10
            Communication score out of 10
            Problem Solving score out of 10
            Confidence score out of 10

            Also provide:

            Overall Score
            Strengths
            Improvements
            """

            response = model.generate_content(
                prompt
            )

            st.subheader(
                "📊 AI Interview Scorecard"
            )

            st.write(
                response.text
            )