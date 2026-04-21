@startuml
title Class Diagram

class User {
    + String id
    + String name
    + String email
    + String role
    + List skills
    + Float reputation
    + Integer workload
    + Integer max_workload
}

class Query {
    + String id
    + String title
    + String description
    + String type
    + String priority
    + Boolean anonymous
    + String status
    + DateTime created_at
    + String assigned_to
    + String ai_analysis
    + String log_signature
    + String resolution
    + DateTime escalated_at
    + List attachments
}

class ChatMessage {
    + Integer id
    + String query_id
    + String sender_id
    + String sender_role
    + String message
    + DateTime created_at
}

class ExpertStatus {
    + String user_id
    + Boolean is_online
    + DateTime last_active
}

User "1" -- "*" Query : creates/assigned_to
Query "1" *-- "*" ChatMessage : contains
User "1" -- "1" ExpertStatus : has

@enduml
