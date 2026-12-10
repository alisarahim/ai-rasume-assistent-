# 📄 AI Resume Assistant

An AI-powered web app that reviews your resume, rewrites it, matches it to a job and writes a cover letter. Built with **Python**, **Streamlit** and the **Groq API**.

**Live demo:** _add your Streamlit link here_

## Features
- **Review:** score out of 100, strengths, weaknesses, missing keywords and fixes
- **Improve:** rewrites weak bullet points (Before / After) in a professional, confident or creative tone
- **Job match:** compares your resume with a job description and shows missing skills
- **Cover letter:** writes a one-page cover letter for a role
- Upload a PDF or TXT resume, or paste the text
- Answers appear live while the AI is writing (streaming)

## Tech stack
| Tool | Use |
|------|-----|
| Python | main language |
| Streamlit | web interface |
| Groq API | fast AI responses |
| pypdf | reading PDF resumes |

## Run it on your computer
1. Install Python from python.org
2. Download this repo and open a terminal in the folder
3. Install the libraries:
   ```
   pip install -r requirements.txt
   ```
4. Get a free API key from console.groq.com
5. Start the app:
   ```
   streamlit run app.py
   ```
6. Paste your Groq API key in the sidebar and upload your resume

## Deploy on Streamlit Cloud
1. Push this repo to GitHub
2. Go to share.streamlit.io, click **Create app** and select this repo and `app.py`
3. In **Advanced settings → Secrets** add:
   ```
   GROQ_API_KEY = "your_key_here"
   ```
4. Click **Deploy**

> Never upload your real API key to GitHub. The `.gitignore` file keeps `secrets.toml` out of the repo.

## What I learned
- Calling an AI model through an API and streaming its answer
- Writing good prompts for different tasks (review, rewrite, match, cover letter)
- Building a clean web UI with Streamlit
- Using Git and GitHub, and deploying an app

## Author
Ali Sarahim, built as part of Module 05 (AI Tools & Mini Project).
