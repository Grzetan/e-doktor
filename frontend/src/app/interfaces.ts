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

export interface EngineOutput {
    is_final: boolean;
    ranking: Disease[];
}