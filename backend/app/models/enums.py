from enum import Enum


class RoleEnum(str, Enum):
    MEISTER = "meister"
    WERKSTATTLEITER = "werkstattleiter"
    MITARBEITENDE = "mitarbeitende"
    BEREICHSLEITER = "bereichsleiter"


class DepartmentEnum(str, Enum):
    SCHLOSSEREI = "schlosserei"
    ELEKTROWERKSTATT = "elektrowerkstatt"


class TicketStatusEnum(str, Enum):
    NEU = "neu"
    IN_KLAERUNG = "in_klaerung"
    ZUGEWIESEN = "zugewiesen"
    IN_BEARBEITUNG = "in_bearbeitung"
    ERLEDIGT = "erledigt"


class TicketPriorityEnum(str, Enum):
    NIEDRIG = "niedrig"
    MITTEL = "mittel"
    HOCH = "hoch"
    KRITISCH = "kritisch"
