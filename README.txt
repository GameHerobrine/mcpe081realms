= Realms for MCPE 0.8.1 =
A simple realms implementation i made to test mcpe081decomp

= Running =
Requires python & flask
(8000 is https://authserver.mojang.com, 8001 is https://peoapi.minecraft.net)
flask --app realms run -p 8000 --host 0.0.0.0
flask --app peoapi run -p 8001 --host 0.0.0.0
