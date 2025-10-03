import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';

interface AskAdviceResponse {
  advice?: string;
  personalized?: boolean;
  note?: string;
  message?: string; // when non-business related
}

@Injectable({ providedIn: 'root' })
export class AdviceService {
  private readonly api = environment.apiBaseUrl + '/api';
  constructor(private http: HttpClient) {}

  askAdvice(question: string, onboarding_id?: number | string): Observable<AskAdviceResponse> {
    return this.http.post<AskAdviceResponse>(`${this.api}/ask-advice/`, { question, onboarding_id });
  }
}
