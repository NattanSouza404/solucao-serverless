import { Component, OnInit, ViewChild, inject, signal } from '@angular/core';
import { CreateMonitorRequest, Monitor, MonitorsService } from './services/monitors.service';
import { HeaderComponent } from './components/header/header.component';
import { MonitorFormComponent } from './components/monitor-form/monitor-form.component';
import { MonitorListComponent } from './components/monitor-list/monitor-list.component';
import { MonitorDetailsComponent } from './components/monitor-details/monitor-details.component';

@Component({
  imports: [HeaderComponent, MonitorFormComponent, MonitorListComponent, MonitorDetailsComponent],
  selector: 'app-root',
  styleUrl: './app.css',
  templateUrl: './app.html',
})
export class App implements OnInit {
  private readonly monitorsService = inject(MonitorsService);

  @ViewChild(MonitorFormComponent) private formComponent?: MonitorFormComponent;

  protected readonly monitors = signal<Monitor[]>([]);
  protected readonly selectedMonitor = signal<Monitor | null>(null);
  protected readonly checks = signal<unknown[]>([]);
  protected readonly incidents = signal<unknown[]>([]);
  protected readonly loading = signal<boolean>(false);
  protected readonly errorMessage = signal<string | null>(null);
  protected readonly successMessage = signal<string | null>(null);

  ngOnInit(): void {
    this.carregarMonitores();
  }

  carregarMonitores(): void {
    this.loading.set(true);
    this.errorMessage.set(null);

    this.monitorsService.listar().subscribe({
      next: (itens) => {
        this.monitors.set(itens || []);
        this.loading.set(false);
      },
      error: (err) => {
        this.errorMessage.set(err.error?.message || err.message || 'Falha ao listar monitores.');
        this.loading.set(false);
      },
    });
  }

  criarMonitor(dados: CreateMonitorRequest): void {
    this.loading.set(true);
    this.errorMessage.set(null);
    this.successMessage.set(null);

    this.monitorsService.criar(dados).subscribe({
      next: () => {
        this.successMessage.set('Monitor criado com sucesso!');
        this.formComponent?.reset();
        this.carregarMonitores();
      },
      error: (err) => {
        this.errorMessage.set(err.error?.message || err.message || 'Falha ao criar monitor.');
        this.loading.set(false);
      },
    });
  }

  alternarStatus(monitor: Monitor): void {
    this.loading.set(true);
    this.errorMessage.set(null);

    const acao$ = monitor.enabled
      ? this.monitorsService.desativar(monitor.id)
      : this.monitorsService.ativar(monitor.id);

    acao$.subscribe({
      next: () => this.carregarMonitores(),
      error: (err) => {
        this.errorMessage.set(err.error?.message || err.message || 'Falha ao alterar status.');
        this.loading.set(false);
      },
    });
  }

  removerMonitor(monitor: Monitor): void {
    this.loading.set(true);
    this.errorMessage.set(null);

    this.monitorsService.remover(monitor.id).subscribe({
      next: () => {
        if (this.selectedMonitor()?.id === monitor.id) {
          this.selectedMonitor.set(null);
          this.checks.set([]);
          this.incidents.set([]);
        }
        this.carregarMonitores();
      },
      error: (err) => {
        this.errorMessage.set(err.error?.message || err.message || 'Falha ao remover monitor.');
        this.loading.set(false);
      },
    });
  }

  verDetalhes(monitor: Monitor): void {
    this.selectedMonitor.set(monitor);
    this.monitorsService.listarChecks(monitor.id).subscribe({
      next: (data) => this.checks.set(data || []),
      error: () => this.checks.set([]),
    });
    this.monitorsService.listarIncidentes(monitor.id).subscribe({
      next: (data) => this.incidents.set(data || []),
      error: () => this.incidents.set([]),
    });
  }
}
