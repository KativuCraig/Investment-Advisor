import { Component } from '@angular/core';
import { FormBuilder, Validators } from '@angular/forms';
import { AuthService } from '../../services/auth.service';
import { Router } from '@angular/router';

@Component({
  selector: 'app-login',
  templateUrl: './login.component.html',
  styleUrls: ['./login.component.scss']
})
export class LoginComponent {
  constructor(private fb: FormBuilder, private auth: AuthService, private router: Router) {}
  loading = false;
  error: string | null = null;

  form = this.fb.group({
    email: ['', [Validators.required, Validators.email]],
    password: ['', [Validators.required, Validators.minLength(8)]]
  });

  async onSubmit() {
    this.error = null;
    if (this.form.invalid) return;
    this.loading = true;
    try {
      await this.auth.login(this.form.value.email!, this.form.value.password!).toPromise();
      this.router.navigateByUrl('/advice');
    } catch (e: any) {
      this.error = e?.error?.detail || 'Login failed';
    } finally {
      this.loading = false;
    }
  }
}
