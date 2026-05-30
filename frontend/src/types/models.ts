export type Status =
  | "nuevo"
  | "en_proceso"
  | "negociacion"
  | "ganado"
  | "perdido"
  | "desactivado";
export type Priority = "alta" | "media" | "baja";
export type Currency = "CLP" | "USD" | "EUR" | "MXN";

export interface UserBase {
  id: string;
  name: string;
  email: string;
  created_at: string;
}

export interface User extends UserBase {
  password_hash: string;
}

export interface OpportunityBase {
  id: string;
  title: string;
  description?: string;
  status: Status;
  priority: Priority;
  estimated_value: number;
  currency: Currency;
  responsible_id: string;
  next_followup?: string;
  observations?: string;
  created_at: string;
  updated_at: string;
  active: boolean;
}

export interface OpportunityCreate {
  title: string;
  description?: string;
  status: Status;
  priority: Priority;
  estimated_value: number;
  currency: Currency;
  responsible_id: string;
  next_followup?: string;
  observations?: string;
}

export interface OpportunityUpdate {
  title?: string;
  description?: string;
  status?: Status;
  priority?: Priority;
  estimated_value?: number;
  currency?: Currency;
  responsible_id?: string;
  next_followup?: string;
  observations?: string;
  active?: boolean;
}

export interface OpportunityFilter {
  status?: Status;
  responsible_id?: string;
  priority?: Priority;
  search?: string;
  page?: number;
  page_size?: number;
}

export interface OpportunityListResponse {
  total: number;
  page: number;
  page_size: number;
  opportunities: OpportunityBase[];
}

export interface AISummaryBase {
  id: string;
  opportunity_id: string;
  summary: string;
  priority_recommendation: string;
  created_at: string;
}

export interface AISummaryCreate {
  opportunity_id: string;
  summary: string;
  priority_recommendation: string;
}

export interface AISummary extends AISummaryBase {}

export interface AIQueryRequest {
  question: string;
  filters?: OpportunityFilter;
}

export interface AIQueryResponse {
  answer: string;
  opportunities?: OpportunityBase[];
  trace_id?: string;
}

export interface AuthRequest {
  email: string;
  password: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: UserBase;
}

export interface HealthCheckResponse {
  status: "ok";
  timestamp: string;
  service: string;
  version: string;
}
