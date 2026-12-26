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
    return this.http.post<Monitor>(`${this.endpoint}/${id}/enable`, {});
  }

  desativar(id: string): Observable<Monitor> {
    return this.http.post<Monitor>(`${this.endpoint}/${id}/disable`, {});
  }

  remover(id: string): Observable<void> {
    return this.http.delete<void>(`${this.endpoint}/${id}`);
  }

  listarChecks(id: string): Observable<unknown[]> {
    return this.http.get<unknown[]>(`${this.endpoint}/${id}/checks`);
  }

  listarIncidentes(id: string): Observable<unknown[]> {
    return this.http.get<unknown[]>(`${this.endpoint}/${id}/incidents`);
  }
}

export interface Monitor {
  monitor_id: string;
  name: string;
  url: string;
  method: string;
  interval_seconds: number;
  timeout_seconds: number;
  expected_status: number;
  enabled: boolean;
  created_at?: string;
  updated_at?: string;
}

export interface CreateMonitorRequest {
  name: string;
  url: string;
  method?: string;
  interval_seconds?: number;
  timeout_seconds?: number;
  expected_status?: number;
}