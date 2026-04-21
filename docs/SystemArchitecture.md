@startuml
title System Architecture

package "Client Layer" {
    [React Application - Vite] as UI
}

package "Backend Layer - FastAPI" {
    [REST API Endpoints\n(main.py)] as API
    [Security & Crypto\n(crypto.py)] as Auth
    [AI Agent\n(agent.py)] as AI
}

database "Data Storage Layer" {
    [SQLite\n(benchai.db)] as DB
    folder "Local File System\n(/uploads)" as Uploads
}

cloud "External Services" {
    [OpenAI / LLM APIs] as LLM
}

UI <--> API : HTTP JSON requests
API <--> Auth
API <--> AI
AI <--> LLM : Prompt / Completion
API <--> DB : SQL Queries
API <--> Uploads : Read / Write

@enduml
