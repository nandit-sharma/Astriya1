# Astriya - Nakshatra Birthday Celebration App

## Overview

Astriya is a full-stack application designed to celebrate birthdays based on the Hindu astrological concept of Nakshatra. Instead of a fixed date, the application calculates the exact day and time each year when the Moon returns to the same nakshatra (lunar mansion) it occupied at the time of a person's birth.

The project consists of a Python FastAPI backend for the core astrological calculations and a Flutter frontend for user interaction.

## Style, Design, and Features

### Backend (Python/FastAPI)
- **Astrological Engine**: Uses the `pyswisseph` library to accurately compute the Moon's sidereal longitude based on the Lahiri ayanamsha.
- **API Endpoints**:
    - `POST /register`: Registers a new user with their birth details.
    - `POST /compute`: Computes future nakshatra birthdays for a user.
    - `GET /events`: Retrieves the computed birthday events for a user.
    - `POST /scheduler/run`: A batch endpoint for scheduled tasks, like recalculating events for the upcoming year.
- **Database**: Integrates with Google Cloud Firestore for storing user data and computed events.
- **Containerized**: Includes a `Dockerfile` for easy deployment to services like Google Cloud Run.

### Frontend (Flutter)
- **Modern UI**: A clean and intuitive user interface built with Flutter.
- **Firebase Integration**: Uses Firebase for authentication, data storage (via Firestore), and push notifications (FCM).
- **User Flow**:
    1.  **Login/Register**: Simple user authentication.
    2.  **Birth Details**: A guided form to input birth date, time, timezone, and location.
    3.  **Home Screen**: A dashboard displaying a list of upcoming nakshatra birthdays.
    4.  **Event Details**: A screen showing details for a specific nakshatra birthday, with an option to add it to a calendar.
- **Cross-Platform**: Designed to run on both Android and iOS from a single codebase.

## Current Plan

This is the initial setup of the Astriya project. The plan is to build out the complete MVP as described in the user's request.

**Steps:**
1.  **Create Project Structure**: Establish the folder and file layout for the backend and frontend.
2.  **Implement Backend**:
    -   Define Python dependencies in `requirements.txt`.
    -   Create the `Dockerfile` for the backend service.
    -   Implement the core nakshatra calculation logic in `swisseph_utils.py`.
    -   Write unit tests for the nakshatra calculations.
    -   Set up the Firestore client wrapper.
    -   Implement the FastAPI application with all endpoints.
3.  **Implement Frontend**:
    -   Set up a new Flutter project.
    -   Add all necessary dependencies to `pubspec.yaml`.
    -   Build the screen layouts for login, setup, home, and event details.
    -   Implement the services to communicate with the backend API and Firestore.
    -   Set up FCM for push notifications.
4.  **Documentation & CI/CD**:
    -   Create a comprehensive `README.md` with setup and deployment instructions.
    -   Create a `NEXT-STEPS.md` file for future enhancements.
    -   Set up a GitHub Actions workflow for continuous integration.
5.  **Final Review**: Ensure the application is runnable locally and ready for deployment.

