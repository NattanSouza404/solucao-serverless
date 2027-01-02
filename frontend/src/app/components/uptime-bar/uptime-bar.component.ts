import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { CheckResponse } from '../../services/monitors.service';

const MAX_RESPONSE_TIME_MS = 5000;
const MAX_HEIGHT = 80;

@Component({
  selector: 'app-uptime-bar',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './uptime-bar.component.html',
})
export class UptimeBarComponent {
  @Input() checks: CheckResponse[] = [];

  get slots(): (CheckResponse | null)[] {
    const latest = [...this.checks]
      .sort((a, b) => new Date(a.timestamp).getTime() - new Date(b.timestamp).getTime())
      .slice(-50);

    return [...Array<null>(50 - latest.length).fill(null), ...latest];
  }

  getBarHeight(check: CheckResponse | null): string {
    if (!check) return '4px';

    const ratio = Math.min(check.response_time_ms / MAX_RESPONSE_TIME_MS, 1);
    const height = 4 + Math.sqrt(ratio) * (MAX_HEIGHT - 4);

    return `${height}px`;
  }

  formatTooltip(check: CheckResponse | null): string {
    if (!check) {
      return 'Sem check';
    }

    const timestamp = new Date(check.timestamp).toLocaleString('pt-BR');
    const failureReason = check.failure_reason ? ` | ${check.failure_reason}` : '';

    return `${timestamp} | HTTP ${check.status_code ?? 'N/A'} | ${check.response_time_ms}ms ${failureReason}`;
  }
}
