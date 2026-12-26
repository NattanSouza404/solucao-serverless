import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Monitor, MonitorsService } from './services/monitors.service';

@Component({
  imports: [CommonModule, FormsModule],
  selector: 'app-root',
  styleUrl: './app.css',
  templateUrl: './app.html',
})
export class App implements OnInit {
  private readonly monitorsService = inject(MonitorsService);

  protected readonly monitors = signal<Monitor[]>([]);
  protected readonly selectedMonitor = signal<Monitor | null>(null);
  protected readonly checks = signal<unknown[]>([]);
  protected readonly incidents = signal<unknown[]>([]);
  protected readonly loading = signal<boolean>(false);
  protected readonly errorMessage = signal<string | null>(null);
  protected readonly successMessage = signal<string | null>(null);

  name = '';
  url = '';
  method = 'GET';
  intervalSeconds = 60;
  timeoutSeconds = 10;
  expectedStatus = 200;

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

  criarMonitor(): void {
    if (!this.name.trim() || !this.url.trim()) {
      this.errorMessage.set('Informe o nome e a URL do monitor.');
      return;
    }

    this.loading.set(true);
    this.errorMessage.set(null);
    this.successMessage.set(null);

    this.monitorsService
      .criar({
        name: this.name.trim(),
        url: this.url.trim(),
        method: this.method,
        interval_seconds: this.intervalSeconds,
        timeout_seconds: this.timeoutSeconds,
        expected_status: this.expectedStatus,
      })
      .subscribe({
        next: () => {
          this.successMessage.set('Monitor criado com sucesso!');
          this.name = '';
          this.url = '';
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
      ? this.monitorsService.desativar(monitor.monitor_id)
      : this.monitorsService.ativar(monitor.monitor_id);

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

    this.monitorsService.remover(monitor.monitor_id).subscribe({
      next: () => {
        if (this.selectedMonitor()?.monitor_id === monitor.monitor_id) {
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
    this.monitorsService.listarChecks(monitor.monitor_id).subscribe({
      next: (data) => this.checks.set(data || []),
      error: () => this.checks.set([]),
    });
    this.monitorsService.listarIncidentes(monitor.monitor_id).subscribe({
      next: (data) => this.incidents.set(data || []),
      error: () => this.incidents.set([]),
    });
  }
}
