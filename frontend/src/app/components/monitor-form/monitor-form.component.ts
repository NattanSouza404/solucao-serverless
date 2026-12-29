import { Component, input, output } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { CreateMonitorRequest } from '../../services/monitors.service';

@Component({
  selector: 'app-monitor-form',
  imports: [FormsModule],
  templateUrl: './monitor-form.component.html',
})
export class MonitorFormComponent {
  readonly loading = input<boolean>(false);
  readonly submitMonitor = output<CreateMonitorRequest>();
  readonly validationError = output<string>();

  name = '';
  url = '';
  method = 'GET';
  intervalSeconds = 60;
  timeoutSeconds = 10;
  expectedStatus = 200;

  onSubmit(): void {
    if (!this.name.trim() || !this.url.trim()) {
      this.validationError.emit('Informe o nome e a URL do monitor.');
      return;
    }

    this.submitMonitor.emit({
      name: this.name.trim(),
      url: this.url.trim(),
      method: this.method,
      interval_seconds: this.intervalSeconds,
      timeout_seconds: this.timeoutSeconds,
      expected_status: this.expectedStatus,
    });
  }

  reset(): void {
    this.name = '';
    this.url = '';
  }
}
