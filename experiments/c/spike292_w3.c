/* Spike 292: count [3,1] threshold networks over m relevant + u inert inputs (hidden weights {-1,0,1},
   hidden thresholds [-n, n+1], output v in {-1,0,1}^3, t0 in [-3,4]) computing each f(x).
   usage: spike292_w3 m u   -> lines "m u f count"  (requires m+u <= 6) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned long long u64;
static u64 tabw[200000], tabc[200000]; static int D=0;
static int addtab(u64 w){ for(int i=D-1;i>=0 && i>=D-0;i--); /* linear probe via hash below */ return 0; }
#define HS (1<<20)
static int ht[HS];
static void ins(u64 w){ u64 h=(w*0x9E3779B97F4A7C15ULL)>>44; int i=(int)(h&(HS-1));
  while(ht[i]>=0){ if(tabw[ht[i]]==w){ tabc[ht[i]]++; return; } i=(i+1)&(HS-1); }
  tabw[D]=w; tabc[D]=1; ht[i]=D; D++; }
int main(int argc,char**argv){
  int m=atoi(argv[1]), u=atoi(argv[2]), n=m+u, R=1<<n, M=1<<m, NF=1<<M;
  memset(ht,-1,sizeof ht);
  int np=1; for(int i=0;i<n;i++) np*=3;
  for(int p=0;p<np;p++){ int wt[8],q=p; for(int i=0;i<n;i++){ wt[i]=q%3-1; q/=3; }
    int sums[64]; for(int r=0;r<R;r++){ int s=0; for(int i=0;i<n;i++) if((r>>i)&1) s+=wt[i]; sums[r]=s; }
    for(int t=-n;t<=n+1;t++){ u64 w=0; for(int r=0;r<R;r++) if(sums[r]>=t) w|=1ULL<<r; ins(w); } }
  /* gates */
  u64 gm[256]={0};
  for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++)for(int c=-1;c<=1;c++)for(int t0=-3;t0<=4;t0++){
    int g=0; for(int pt=0;pt<8;pt++){ int s=a*(pt&1)+b*((pt>>1)&1)+c*((pt>>2)&1); if(s>=t0) g|=1<<pt; } gm[g]++; }
  int gl[256], NG=0; for(int g=0;g<256;g++) if(gm[g]) gl[NG++]=g;
  u64 ok0[256][4], ok1[256][4]; memset(ok0,0,sizeof ok0); memset(ok1,0,sizeof ok1);
  for(int Ms=1;Ms<256;Ms++) for(int k=0;k<NG;k++){ int g=gl[k];
    if((g&Ms)==0) ok0[Ms][k>>6]|=1ULL<<(k&63);
    if((g&Ms)==Ms) ok1[Ms][k>>6]|=1ULL<<(k&63); }
  unsigned __int128 *N=calloc(NF,sizeof(unsigned __int128));
  for(int i=0;i<D;i++) for(int j=0;j<D;j++){ u64 wi=tabw[i], wj=tabw[j]; u64 cij=tabc[i]*tabc[j];
    for(int k=0;k<D;k++){ u64 wk=tabw[k];
      int Mx[16]; for(int x=0;x<M;x++) Mx[x]=0;
      for(int r=0;r<R;r++){ int pt=((wi>>r)&1)|(((wj>>r)&1)<<1)|(((wk>>r)&1)<<2); Mx[r&(M-1)]|=1<<pt; }
      u64 v[4]={~0ULL,~0ULL,~0ULL,~0ULL};
      for(int x=0;x<M;x++) for(int q=0;q<4;q++) v[q]&=(ok0[Mx[x]][q]|ok1[Mx[x]][q]);
      for(int q=0;q<4;q++){ u64 b=v[q]; while(b){ int bit=__builtin_ctzll(b); b&=b-1; int kk=q*64+bit; if(kk>=NG) continue;
          int f=0; for(int x=0;x<M;x++) if((ok1[Mx[x]][q]>>bit)&1) f|=1<<x;
          N[f]+=(unsigned __int128)cij*tabc[k]*gm[gl[kk]]; } }
    } }
  for(int f=0;f<NF;f++) if(N[f]){ unsigned __int128 x=N[f]; char buf[64]; int kk=63; buf[kk]=0; do{ buf[--kk]='0'+(int)(x%10); x/=10;}while(x); printf("%d %d %d %s\n",m,u,f,buf+kk); }
  fprintf(stderr,"m=%d u=%d D=%d gates=%d\n",m,u,D,NG);
  return 0;
}
