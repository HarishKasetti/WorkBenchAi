@startuml
title Use Case Diagram
left to right direction

actor Employee
actor "Bench Expert" as BenchExpert
actor "HR/Admin" as HR_Admin

package BenchAI {
    usecase "Submit a Query" as UC1
    usecase "Chat with Assigned Expert" as UC2
    usecase "Check Query Status" as UC3
    usecase "Resolve/Answer Queries" as UC4
    usecase "Update Online Status" as UC5
    usecase "Manage Escalations" as UC6
    usecase "View Metrics\n(Sentiment & Skill Gaps)" as UC7
}

Employee --> UC1
Employee --> UC2
Employee --> UC3

BenchExpert --> UC4
BenchExpert --> UC2
BenchExpert --> UC5

HR_Admin --> UC6
HR_Admin --> UC7
@enduml
