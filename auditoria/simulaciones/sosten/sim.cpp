#include "Arduino.h"
#include "Articulacion.h"
#include "config.h"
uint32_t gMs = 0; int64_t gCuentas = 0;
// Planta: motor en % de duty; G = peso, Fd/Fe = rozamiento dinámico/estático, K = °/s por %, tau. Valores ESTIMADOS a partir del feedforward de config.h, no medidos en el robot.
struct Planta { float K, tau, G, Fd, Fe; float th = 0, w = 0;
  void paso(float u, bool hay12) { const float dt = .001f; const float m = (hay12 ? u : 0) + G, vac = K;
    if (fabsf(w) < .05f && fabsf(m) < Fe) { w = 0; return; }
    const float s = fabsf(w) < .05f ? (m > 0 ? 1 : -1) : (w > 0 ? 1 : -1); const float obj = (m - s * Fd) * vac; const float nw = w + (obj - w) * dt / tau; w = (w != 0 && nw * w < 0) ? 0 : nw; th += w * dt; } };
void caso(const char *n, const ConfigArticulacion &c, Planta p, float q0, float corrida, float corte, bool arreglo) {
  Articulacion a; gMs = 0; p.th = 0; const float inv = (c.sentidoInvertido ? -1 : 1) * (c.encoderInvertido ? -1 : 1);
  auto enc = [&] { gCuentas = llroundf(p.th * c.cuentasPorGrado * inv); }; enc(); a.begin(c); a.frenoEnBanda(true); a.sostener(q0);
  auto tic = [&](bool v) { a.paso(); for (int i = 0; i < 10; i++) { p.paso(a.duty(), v); } enc(); gMs += 10; };
  for (int i = 0; i < 800; i++) tic(true);
  const float firme = a.firme(), qf = a.q();
  p.th += corrida; enc();                      // con los 12 V cortados alguien o algo la corre
  for (int i = 0; i < corte * 100; i++) { tic(false); if (arreglo && i % 100 == 99) { a.reiniciarEstado(); a.sostenerAqui(); } }
  const float uAcum = a.duty(), qv = a.q(); float vm = 0, lo = qv, hi = qv, um = 0;
  for (int i = 0; i < 500; i++) { tic(true); vm = std::max(vm, fabsf(p.w)); lo = std::min(lo, a.q()); hi = std::max(hi, a.q()); um = std::max(um, fabsf(a.duty())); }
  printf("%-46s firme=%d en %.2f | tras %4.0f s sin 12 V: duty pedido %+6.1f %% | al volver: recorre de %.2f a %.2f (%.1f grados), %5.1f grados/s, queda en %.2f%s%s\n", n, (int)firme, qf, corte, uAcum, lo, hi, hi - lo, vm, a.q(), a.error() ? " | corte: " : "", a.error() ? a.error() : "");
}
int main() {
  const Planta J2{.7f, .05f, 8.5f, 16.5f, 26.f}, J3{.7f, .05f, 8.5f, 16.5f, 26.f};
  for (float d : {0.f, -.5f, -1.f, -1.4f, 1.f, 1.4f, 3.f}) { char n[60]; snprintf(n, 60, "J2, corrida %+.1f", d); caso(n, CFG_J2, J2, 20, d, 10, false); }
  for (float t : {2.f, 5.f, 30.f}) { char n[60]; snprintf(n, 60, "J2, corrida -1.0, %.0f s", t); caso(n, CFG_J2, J2, 20, -1, t, false); }
  for (float d : {-1.f, 1.f}) { char n[60]; snprintf(n, 60, "J3, corrida %+.1f", d); caso(n, CFG_J3, J3, 60, d, 10, false); }
  caso("J1 (autobloqueo), corrida -1.0", CFG_J1, {.7f, .05f, 0, 16, 25}, 30, -1, 10, false);
  caso("J2, corrida -1.0 CON «s» cada 1 s", CFG_J2, J2, 20, -1, 10, true); caso("J3, corrida +1.0 CON «s» cada 1 s", CFG_J3, J3, 60, 1, 10, true);
  Articulacion a; gCuentas = 0; a.begin(CFG_J2); a.suelta(); const bool antes = a.modo() == Articulacion::Modo::Suelta; a.reiniciarEstado(); a.sostenerAqui(); printf("H06: suelta antes=%d; después de lo que hace el corte del agente, sostiene=%d\n", antes, a.modo() == Articulacion::Modo::Sostener);
}
