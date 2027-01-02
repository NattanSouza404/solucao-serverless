import { JsonPipe } from '@angular/common';
import { Component, input, output } from '@angular/core';
import { Monitor } from '../../services/monitors.service';
import { UptimeBarComponent } from '../uptime-bar/uptime-bar.component';

@Component({
  selector: 'app-monitor-list',
  imports: [JsonPipe, UptimeBarComponent],
  templateUrl: './monitor-list.component.html',
})
export class MonitorListComponent {
  readonly monitors = input.required<Monitor[]>();
  readonly loading = input<boolean>(false);

  readonly refresh = output<void>();
  readonly toggleStatus = output<Monitor>();
  readonly deleteMonitor = output<Monitor>();
}
