import { Component, input, output } from '@angular/core';
import { Monitor } from '../../services/monitors.service';

@Component({
  selector: 'app-monitor-list',
  templateUrl: './monitor-list.component.html',
})
export class MonitorListComponent {
  readonly monitors = input.required<Monitor[]>();
  readonly loading = input<boolean>(false);

  readonly refresh = output<void>();
  readonly selectMonitor = output<Monitor>();
  readonly toggleStatus = output<Monitor>();
  readonly deleteMonitor = output<Monitor>();
}
