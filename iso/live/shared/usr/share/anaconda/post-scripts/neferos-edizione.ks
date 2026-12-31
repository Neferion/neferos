# Se la ISO era quella di un'altra scheda video, il PC installato si mette a seguire l'edizione giusta
%post --nochroot --log=/tmp/anacoda_custom_logs/neferos-edizione.log
/usr/libexec/neferos-edizione /mnt/sysimage || :
%end
