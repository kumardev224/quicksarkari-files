<?php
// Runs from cron only, kept outside public_html. Pulls signed-by-hash packs from the site's own GitHub folder.
if (PHP_SAPI!=='cli') { http_response_code(404); exit; }
$dir=__DIR__; $web=getenv('PA_WEB')?:dirname(__DIR__).'/public_html';
$raw=getenv('PA_RAW')?:'https://raw.githubusercontent.com/kumardev224/quicksarkari-files/main/sites/pradeshagenda/pkg/';
$api=getenv('PA_RAW')?'':'https://api.github.com/repos/kumardev224/quicksarkari-files/contents/sites/pradeshagenda/pkg/latest.json?ref=main';
function lg($m){global $dir;$f=$dir.'/sync.log';if(@filesize($f)>200000)@rename($f,$f.'.1');file_put_contents($f,date('c').' '.$m."\n",FILE_APPEND);echo $m,"\n";}
function get($u,$h=[]){$c=curl_init($u);curl_setopt_array($c,[CURLOPT_RETURNTRANSFER=>1,CURLOPT_TIMEOUT=>90,CURLOPT_FOLLOWLOCATION=>1,CURLOPT_USERAGENT=>'pradeshagenda-sync',CURLOPT_HTTPHEADER=>$h]);$b=curl_exec($c);$k=curl_getinfo($c,CURLINFO_HTTP_CODE);return $k===200?$b:null;}
$lk=fopen($dir.'/lock','c'); if(!flock($lk,LOCK_EX|LOCK_NB)) exit;
$have=(int)@file_get_contents($dir.'/seq');
$b=$api?get($api,['Accept: application/vnd.github.raw+json']):null; $L=json_decode((string)($b??get($raw.'latest.json')),true);
if(!isset($L['packs'])){lg('no list');exit(1);}
$todo=json_decode((string)@file_get_contents($dir.'/notify.json'),true)?:['u'=>[],'n'=>0];
foreach($L['packs'] as $p){
  if($p['seq']<=$have) continue;
  if($have && $p['seq']!==$have+1 && empty($p['full'])){lg('gap before '.$p['seq']);exit(1);}
  if(!preg_match('/^[a-z0-9-]+\.zip$/',$p['file'])) exit(1);
  $z=get($raw.$p['file']); if($z===null||!hash_equals($p['sha256'],hash('sha256',$z))){lg('bad pack '.$p['seq']);exit(1);}
  $t=$dir.'/pack.zip'; file_put_contents($t,$z); $a=new ZipArchive; if($a->open($t)!==true){lg('zip error');exit(1);}
  for($i=0;$i<$a->numFiles;$i++){ $n=$a->getNameIndex($i); if(substr($n,-1)==='/')continue; if($n[0]==='/'||strpos($n,'..')!==false||strpos($n,'\\')!==false){lg('bad name');exit(1);}
    $o=$web.'/'.$n; if(!is_dir(dirname($o)))mkdir(dirname($o),0755,true); if(file_put_contents($o.'.new',$a->getFromIndex($i))===false||!rename($o.'.new',$o)){lg('write failed '.$n);exit(1);} }
  $a->close(); unlink($t);
  foreach($p['del']??[] as $n){ if(strpos($n,'..')===false && is_file($web.'/'.$n)) { unlink($web.'/'.$n); @rmdir(dirname($web.'/'.$n)); } }
  if(is_file($web.'/default.php')) unlink($web.'/default.php');
  file_put_contents($dir.'/seq',$p['seq']); $have=$p['seq']; lg('published '.$p['seq']);
  foreach($p['urls']??[] as $u) if(is_string($u)&&preg_match('~^/[a-z0-9/-]*$~',$u)) $todo['u'][$u]=1;
  $todo['n']=0; $todo['w']=$todo['i']=false; file_put_contents($dir.'/notify.json',json_encode($todo));
}
// Tell the search engines about new and updated stories: WebSub (Google reads the feed), IndexNow (Bing and others). Retried up to 5 runs.
if($todo['u']){
  $site='https://pradeshagenda.com'; $key='7c1f9a52e8b04d36a9d2e5f4c8b3a610';
  $post=function($u,$b,$t){$c=curl_init($u);curl_setopt_array($c,[CURLOPT_RETURNTRANSFER=>1,CURLOPT_TIMEOUT=>30,CURLOPT_POST=>1,CURLOPT_POSTFIELDS=>$b,CURLOPT_USERAGENT=>'pradeshagenda-sync',CURLOPT_HTTPHEADER=>['Content-Type: '.$t]]);curl_exec($c);return (int)curl_getinfo($c,CURLINFO_HTTP_CODE);};
  $w=empty($todo['w'])?$post(getenv('PA_HUB')?:'https://pubsubhubbub.appspot.com/',http_build_query(['hub.mode'=>'publish','hub.url'=>$site.'/feed.xml']),'application/x-www-form-urlencoded'):204;
  $i=empty($todo['i'])?$post(getenv('PA_INDEXNOW')?:'https://api.indexnow.org/indexnow',json_encode(['host'=>'pradeshagenda.com','key'=>$key,'urlList'=>array_map(fn($u)=>$site.$u,array_keys($todo['u']))],JSON_UNESCAPED_SLASHES),'application/json; charset=utf-8'):200;
  lg('notify '.count($todo['u']).' urls: websub '.$w.', indexnow '.$i);
  $todo['w']=$w>=200&&$w<300; $todo['i']=$i>=200&&$i<300; $todo['n']++;
  if(($todo['w']&&$todo['i'])||$todo['n']>=5) @unlink($dir.'/notify.json'); else file_put_contents($dir.'/notify.json',json_encode($todo));
}
