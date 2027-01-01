# Se c'è Internet il sistema appena installato si aggiorna subito, e al primo avvio è già a posto. Se non ci riesce parte lo stesso, con la
# versione della ISO. Va per ultimo: la versione nuova prende dall'altra tutto quello che gli script di prima hanno deciso
%post --nochroot --log=/tmp/anacoda_custom_logs/neferos-aggiorna.log
/usr/libexec/neferos-aggiorna /mnt/sysimage || :
%end
