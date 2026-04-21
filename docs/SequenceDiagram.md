@startuml
title Sequence Diagram

actor Employee
participant Frontend
participant "Backend API" as Server
participant "AI Agent" as AI
database "SQLite Database" as DB
actor "Bench Expert" as Expert

Employee -> Frontend : Submit Query
Frontend -> Server : POST /queries
Server -> AI : classify_query()
return returns analysis (type, sentiment, skills)

Server -> DB : add_query()
Server -> AI : rag_lookup() (Tier 1 Resolution)

alt Auto-resolved
    AI --> Server : return RAG solution
    Server -> DB : update_query(status='RESOLVED_TIER1')
    Server --> Frontend : return resolved query
else Needs Expert
    AI --> Server : None
    Server -> DB : get_bench_experts()
    Server -> AI : match_bench_expert()
    return best expert matched
    
    alt Expert Available
        Server -> DB : update_query(status='ASSIGNED')
        Server --> Frontend : return assigned query
    else No Expert
        Server -> DB : update_query(status='ESCALATED_TIER3')
        Server --> Frontend : return escalated query
    end
end
@enduml
