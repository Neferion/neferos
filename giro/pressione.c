/* Un gioco finto e un browser finto, su un PC con meno memoria di quella che servirebbe a tutti e due. Misura quanto dura ogni
   fotogramma del gioco: e' cosi' che si vede se le impostazioni della memoria fanno scattare meno. Lo usa esame.py, e gira dentro il PC
   virtuale.   pressione MB_CALDI MB_FREDDI MB_BROWSER SECONDI */
#define _GNU_SOURCE
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/prctl.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <signal.h>
#include <time.h>
#include <unistd.h>

#define PAGINA 4096
static uint64_t seme = 88172645463325252ull;
static inline uint64_t caso(void) { seme ^= seme << 13; seme ^= seme >> 7; seme ^= seme << 17; return seme; }
static double ora(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e3 + t.tv_nsec / 1e6; }

/* Dati veri si comprimono circa a un terzo: un terzo della pagina e' a caso, il resto si ripete */
static void riempi(char *p, size_t pagine) {
    for (size_t i = 0; i < pagine; i++) {
        uint64_t *q = (uint64_t *)(p + i * PAGINA);
        for (int k = 0; k < 512; k++) q[k] = k < 170 ? caso() : (uint64_t)k * 0x0101010101010101ull;
    }
}
static char *prendi(size_t mb) {
    char *p = mmap(NULL, mb << 20, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0);
    if (p == MAP_FAILED) { perror("mmap"); exit(1); }
    riempi(p, mb << 8);
    return p;
}
static int crescente(const void *a, const void *b) { double x = *(double *)a - *(double *)b; return x < 0 ? -1 : x > 0; }

int main(int quanti, char **dati) {
    if (quanti < 5) return 2;
    size_t caldi = atol(dati[1]), freddi = atol(dati[2]), browser = atol(dati[3]);
    int secondi = atoi(dati[4]);
    /* Il browser resta aperto dietro, e ogni tanto una scheda si sveglia */
    pid_t figlio = fork();
    if (!figlio) {
        prctl(PR_SET_PDEATHSIG, SIGKILL); /* se il gioco finisce male, il browser non deve restare */
        seme = 1234567; char *p = prendi(browser); size_t pagine = browser << 8;
        for (;;) { size_t da = caso() % (pagine - 6000); for (size_t i = 0; i < 6000; i++) p[(da + i) * PAGINA]++; usleep(500000); }
    }
    char *a = prendi(caldi), *b = prendi(freddi);
    (void)b;
    sleep(12);
    size_t pagine = caldi << 8; int massimo = secondi * 60, fatti = 0;
    double *tempi = malloc(sizeof(double) * massimo), fine = ora() + secondi * 1e3; volatile uint64_t somma = 0;
    while (ora() < fine && fatti < massimo) {
        double inizio = ora();
        /* Un fotogramma tocca pagine vicine fra loro (modelli, suoni) e pagine sparse */
        for (int g = 0; g < 24; g++) { size_t da = caso() % (pagine - 64); for (int i = 0; i < 64; i++) { somma += a[(da + i) * PAGINA]; a[(da + i) * PAGINA + 8]++; } }
        for (int i = 0; i < 500; i++) somma += a[(caso() % pagine) * PAGINA + 16];
        double durata = ora() - inizio;
        tempi[fatti++] = durata;
        if (durata < 16.6) usleep((16.6 - durata) * 1000);
    }
    kill(figlio, SIGKILL); waitpid(figlio, NULL, 0);
    struct rusage u; getrusage(RUSAGE_SELF, &u);
    qsort(tempi, fatti, sizeof(double), crescente);
    double totale = 0; int lenti = 0; for (int i = 0; i < fatti; i++) { totale += tempi[i]; lenti += tempi[i] > 16.6; }
    printf("fotogrammi %d, memoria toccata in media %.2f ms, il 99%% sotto %.2f, il 99,9%% sotto %.2f, il peggiore %.1f; in ritardo %.2f%%; letture dallo scambio %ld\n",
           fatti, totale / fatti, tempi[(int)(fatti * .99)], tempi[(int)(fatti * .999)], tempi[fatti - 1], 100.0 * lenti / fatti, u.ru_majflt);
    return 0;
}
