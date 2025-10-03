import { Component } from '@angular/core';
import { FormBuilder, Validators } from '@angular/forms';
import { AuthService } from '../../services/auth.service';
import { Router } from '@angular/router';

@Component({
  selector: 'app-register',
  templateUrl: './register.component.html',
  styleUrls: ['./register.component.scss']
})
export class RegisterComponent {
  constructor(private fb: FormBuilder, private auth: AuthService, private router: Router) {}
  loading = false;
  error: string | null = null;

  form = this.fb.group({
    full_name: ['', [Validators.required, Validators.minLength(2)]],
    email: ['', [Validators.required, Validators.email]],
    password: ['', [Validators.required, Validators.minLength(8)]],
    confirm_password: ['', [Validators.required]]
  });

  async onSubmit() {
    this.error = null;
    if (this.form.invalid) return;
    this.loading = true;
    try {
      await this.auth.register(this.form.value).toPromise();
      this.router.navigateByUrl('/login');
    } catch (e: any) {
      this.error = e?.error?.message || 'Registration failed';
    } finally {
      this.loading = false;
    }
  }
}
