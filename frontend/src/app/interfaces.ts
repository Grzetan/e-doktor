export interface Response {
    valid: boolean;
    message: any;
}

export interface Message {
    message: string;
    author: string;
}

export interface Disease{
    name: string;
    final_score: number;
}

export interface Property{
    name: string;
    value: any;
    type: string;
}

export interface Symptom{
    name: string;
    properties: Property[];
    present: boolean;
}

export interface EngineOutput {
    is_final: boolean;
    ranking: Disease[];
    symptoms: Symptom[];
}