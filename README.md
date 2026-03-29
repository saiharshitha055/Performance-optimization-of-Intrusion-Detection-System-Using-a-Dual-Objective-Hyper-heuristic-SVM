# Bi-Objective Hyper-Heuristic Support Vector Machines for Big Data Cyber-Security

A comprehensive Django-based web application for intrusion detection using hyper-heuristic optimization and Support Vector Machines (SVM) for big data cybersecurity.

## 🏗️ System Architecture

### Core Components:
1. **User Management**: Registration, authentication, and role-based access (Admin/User)
2. **Dataset Management**: Upload and preprocessing of cybersecurity datasets (KDD Cup 99, NSL-KDD, CICIDS2017, UNSW-NB15)
3. **ML Pipeline**: Hyper-heuristic feature selection using Genetic Algorithm + Bi-objective SVM training
4. **Detection Engine**: Real-time anomaly detection with alerting
5. **Dashboard**: Visualization of results, performance metrics, and system monitoring

### Technology Stack:
- **Backend**: Django 4.2.7, Django REST Framework
- **Database**: MySQL
- **ML Libraries**: scikit-learn, DEAP (Genetic Algorithm), pandas, numpy
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap
- **Authentication**: Django's built-in auth with custom user model

## 🚀 Quick Start

### Prerequisites:
- Python 3.8+
- MySQL Server
- Git

### Installation:

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd bigdata_cybersec
