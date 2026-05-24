import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ApiService } from './api';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class App {
  selectedFile: File | null = null;
  uploading = false;
  uploadMessage = '';

  question = '';
  asking = false;
  answer = '';
  intent = '';

  searchQuery = '';
  searching = false;
  searchResults: string[] = [];

  constructor(private apiService: ApiService) {}

  onFileSelect(event: any) {
    this.selectedFile = (event.target as HTMLInputElement).files![0];
    this.uploadMessage = '';
  }

  uploadFile() {
    if (!this.selectedFile) return;
    this.uploading = true;
    this.apiService.uploadPDF(this.selectedFile).subscribe({
      next: (res: any) => {
        this.uploadMessage = `✅ ${res.filename} uploaded successfully!`;
        this.uploading = false;
      },
      error: () => {
        this.uploadMessage = '❌ Upload failed. Check FastAPI is running.';
        this.uploading = false;
      }
    });
  }

  askQuestion() {
    if (!this.question) return;
    this.asking = true;
    this.answer = '';
    this.apiService.askQuestion(this.question).subscribe({
      next: (res: any) => {
        this.answer = res.answer;
        this.intent = res.intent;
        this.asking = false;
      },
      error: () => {
        this.answer = 'Error. Check FastAPI is running.';
        this.asking = false;
      }
    });
  }

  search() {
    if (!this.searchQuery) return;
    this.searching = true;
    this.searchResults = [];
    this.apiService.searchDocuments(this.searchQuery).subscribe({
      next: (res: any) => {
        this.searchResults = res.combined_results || [];
        this.searching = false;
      },
      error: () => {
        this.searching = false;
      }
    });
  }
}