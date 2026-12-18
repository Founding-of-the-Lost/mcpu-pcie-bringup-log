$e='C:\Users\<user>\MCPU-driver\mcpupcie.exe'; $C='C:\Users\<user>\MCPU-driver\campaigns'; $R='C:\Users\<user>\MCPU-driver\results'
& $e info; "info_exit=$LASTEXITCODE"
if ($LASTEXITCODE -eq 0) {
  & $e query 1000; "query_exit=$LASTEXITCODE"
  if ($LASTEXITCODE -eq 0) {
    foreach ($c in 'counter','primary','context') { & $e replay "$C\restored-c11-$c-raw.jsonl" "$R\pcie-$c-replies.jsonl"; "replay_${c}_exit=$LASTEXITCODE" }
  }
}
