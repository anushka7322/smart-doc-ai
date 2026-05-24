import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({
  providedIn: 'root'
})
export class ApiService {
  private baseUrl = 'http://127.0.0.1:8000';

  constructor(private http: HttpClient) {}

  uploadPDF(file: File): Observable<any> {
    const formData = new FormData();
    formData.append('file', file);
    return this.http.post(`${this.baseUrl}/upload`, formData);
  }

  askQuestion(question: string): Observable<any> {
    return this.http.post(
      `${this.baseUrl}/smart-ask?question=${encodeURIComponent(question)}`, {}
    );
  }

  searchDocuments(query: string): Observable<any> {
    return this.http.post(
      `${this.baseUrl}/search?query=${encodeURIComponent(query)}`, {}
    );
  }
}