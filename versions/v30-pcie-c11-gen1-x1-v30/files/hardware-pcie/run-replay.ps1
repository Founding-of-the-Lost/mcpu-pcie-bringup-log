$exe='C:\Users\<user>\MCPU-driver\mcpupcie.exe'; $dir='C:\Users\<user>\MCPU-driver\campaigns'; $res='C:\Users\<user>\MCPU-driver\results'
foreach ($camp in 'counter','primary','context') { & $exe replay "$dir\restored-c11-$camp-raw.jsonl" "$res\pcie-$camp-replies.jsonl"; "replay_${camp}_exit=$LASTEXITCODE" }
