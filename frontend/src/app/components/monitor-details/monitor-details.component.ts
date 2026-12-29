import { JsonPipe } from '@angular/common';
import { Component, input, output } from '@angular/core';
import { Monitor } from '../../services/monitors.service';

@Component({
  selector: 'app-monitor-details',
  imports: [JsonPipe],
  templateUrl: './monitor-details.component.html',
})
export class MonitorDetailsComponent {
  readonly monitor = input.required<Monitor>();
  readonly checks = input<unknown[]>([]);
  readonly incidents = input<unknown[]>([]);

  readonly close = output<void>();
}
