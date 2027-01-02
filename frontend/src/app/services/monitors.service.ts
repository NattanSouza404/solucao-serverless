import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';

@Injectable({
  providedIn: 'root'
})
export class MonitorsService {
  private readonly http = inject(HttpClient);
  private readonly endpoint = `${environment.apiUrl}/monitors`;

  listar(): Observable<Monitor[]> {
    return this.http.get<Monitor[]>(this.endpoint);
  }

  buscarPorId(id: string): Observable<Monitor> {
    return this.http.get<Monitor>(`${this.endpoint}/${id}`);
  }

  criar(dados: CreateMonitorRequest): Observable<Monitor> {
    return this.http.post<Monitor>(this.endpoint, dados);
  }

  atualizar(id: string, dados: Partial<CreateMonitorRequest>): Observable<Monitor> {
    return this.http.put<Monitor>(`${this.endpoint}/${id}`, dados);
  }

  ativar(id: string): Observable<Monitor> {
    return this.http.patch<Monitor>(`${this.endpoint}/${id}/enabled`, { enabled: true });
  }

  desativar(id: string): Observable<Monitor> {
    return this.http.patch<Monitor>(`${this.endpoint}/${id}/enabled`, { enabled: false });
  }

  remover(id: string): Observable<void> {
    return this.http.delete<void>(`${this.endpoint}/${id}`);
  }
}

export interface Monitor {
  id: string;
  name: string;
  url: string;
  method: string;
  interval_seconds: number;
  timeout_seconds: number;
  expected_status: number;
  enabled: boolean;
  created_at?: string;
  updated_at?: string;
  checks?: CheckResponse[];
  incidents?: IncidentResponse[];
}

export interface CreateMonitorRequest {
  name: string;
  url: string;
  method?: string;
  interval_seconds?: number;
  timeout_seconds?: number;
  expected_status?: number;
}

export interface CheckResponse {
  id: string;
  monitor_id: string;
  timestamp: string;
  status_code: number | null;
  response_time_ms: number;
  success: boolean;
  failure_reason: string | null;
}

export interface IncidentResponse {
  id: string;
  monitor_id: string;
  state: 'OPEN' | 'RESOLVED';
  opened_at: string;
  resolved_at: string | null;
  failure_count: number;
}