#include <stdint.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/wait.h>
int main(int argc, char **argv){
    int n=argc==2?atoi(argv[1]):1;
    if(n<1 || n>64)return 2;
    for(int i=0;i<n;i++){
        int p=fork();
        if(p<0)return 3;
        if(!p){
            uint64_t x=i+1;
            for(int j=0;j<140000000;j++){
                x^=x<<13;
                x^=x>>7;
                x^=x<<17;
            }
            _exit(x==0);
        }
    }
    int r;
    while(n--)if(wait(&r)<0||r!=0)return 4;
    return 0;
}
