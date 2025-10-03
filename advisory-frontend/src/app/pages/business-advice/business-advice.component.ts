import { Component } from '@angular/core';
import { FormBuilder, Validators } from '@angular/forms';
import { AdviceService } from '../../services/advice.service';

@Component({
  selector: 'app-business-advice',
  templateUrl: './business-advice.component.html',
  styleUrls: ['./business-advice.component.scss']
})
export class BusinessAdviceComponent {
  constructor(private fb: FormBuilder, private advice: AdviceService) {}

  loading = false;
  result: string | null = null;
  note: string | null = null;
  error: string | null = null;
  domainMessage: string | null = null;

  form = this.fb.group({
    question: ['', [Validators.required, Validators.minLength(5)]],
    onboarding_id: ['']
  });

  async onSubmit() {
    this.result = null;
    this.error = null;
    this.note = null;
    this.domainMessage = null;
    if (this.form.invalid) return;
    this.loading = true;
    try {
      const { question, onboarding_id } = this.form.value;
      const response = await this.advice.askAdvice(question!, onboarding_id || undefined).toPromise();
      if (response?.advice) {
        this.result = response.advice;
        this.note = response?.note ?? null;
      } else if (response?.message) {
        this.domainMessage = response.message;
      }
    } catch (e: any) {
      this.error = e?.error?.message || e?.message || 'Request failed';
    } finally {
      this.loading = false;
    }
  }
}
