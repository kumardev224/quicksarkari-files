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
// Telegram channel alerts. The bot token is only in telegram.txt next to this file (never in GitHub); no token = no alerts.
$tok=trim((string)@file_get_contents($dir.'/telegram.txt')); if(!preg_match('/^\d+:[\w-]{30,}$/',$tok)){ if($tok!=='')lg('telegram: telegram.txt does not hold a valid token'); $tok=''; }
$chat='@pradeshagenda'; $tg=json_decode((string)@file_get_contents($dir.'/tgqueue.json'),true)?:[];
$bot=function($m,$b)use($tok){$c=curl_init((getenv('PA_TG')?:'https://api.telegram.org').'/bot'.$tok.'/'.$m);curl_setopt_array($c,[CURLOPT_RETURNTRANSFER=>1,CURLOPT_TIMEOUT=>30,CURLOPT_POST=>1,CURLOPT_POSTFIELDS=>json_encode($b,JSON_UNESCAPED_UNICODE|JSON_UNESCAPED_SLASHES),CURLOPT_HTTPHEADER=>['Content-Type: application/json']]);return json_decode((string)curl_exec($c),true)?:['ok'=>false,'error_code'=>0,'description'=>'no answer'];};
if($tok && @file_get_contents($dir.'/tgcheck')!==($h=hash('sha256',$tok))){ // new token: check it without posting anything
  $a=$bot('getMe',[]); if(!$a['ok']) lg('telegram: token refused: '.$a['description']); else { $b=$bot('getChatMember',['chat_id'=>$chat,'user_id'=>$a['result']['id']]); $can=$b['ok']&&!empty($b['result']['can_post_messages']);
    lg('telegram: bot @'.$a['result']['username'].($can?' is ready to post in ':' cannot post yet in ').$chat.($can?'':' ('.($b['description']??$b['result']['status']??'').')')); if($can) file_put_contents($dir.'/tgcheck',$h); } }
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
  if($tok) foreach($p['alerts']??[] as $x) if(isset($x['u'],$x['t'],$x['s'],$x['k'])&&is_string($x['u'])&&preg_match('~^/[a-z0-9/-]+/$~',$x['u'])){ $tg[$x['u']]=$x+['at'=>time(),'n'=>0]; }
  if($tok) file_put_contents($dir.'/tgqueue.json',json_encode($tg,JSON_UNESCAPED_UNICODE));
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
if($tok && $tg){
  $e=fn($x)=>htmlspecialchars((string)$x,ENT_NOQUOTES);
  foreach($tg as $u=>$x){
    $link='https://pradeshagenda.com'.$u;
    $txt=($x['k']==='upd'?'🔄 <b>अपडेट: ':'📰 <b>').$e($x['t'])."</b>\n\n".$e($x['s'])."\n\n👉 पूरी खबर: ".$link; $r=['ok'=>false]; $im=$web.($x['i']??'');
    if(preg_match('~^/media/[a-z0-9-]+\.webp$~',$x['i']??'')&&is_file($im)){ // the story's own poster as the photo, text as its caption
      $jpg=$dir.'/tgphoto.jpg'; $g=function_exists('imagecreatefromwebp')?@imagecreatefromwebp($im):false; $ok=$g&&imagejpeg($g,$jpg,92);
      $c=curl_init((getenv('PA_TG')?:'https://api.telegram.org').'/bot'.$tok.'/sendPhoto'); curl_setopt_array($c,[CURLOPT_RETURNTRANSFER=>1,CURLOPT_TIMEOUT=>60,CURLOPT_POST=>1,CURLOPT_POSTFIELDS=>['chat_id'=>$chat,'parse_mode'=>'HTML','caption'=>$txt,'photo'=>$ok?new CURLFile($jpg,'image/jpeg','photo.jpg'):new CURLFile($im,'image/webp','photo.webp')]]);
      $r=json_decode((string)curl_exec($c),true)?:['ok'=>false,'error_code'=>0,'description'=>'no answer']; @unlink($jpg);
      if(!$r['ok']) lg('telegram photo failed '.$u.($ok?' (jpg)':' (webp)').': '.$r['description']);
    }
    if(!$r['ok']&&($r['error_code']??400)===400) $r=$bot('sendMessage',['chat_id'=>$chat,'parse_mode'=>'HTML','text'=>$txt,'link_preview_options'=>['url'=>$link,'prefer_large_media'=>true,'show_above_text'=>true]]);
    if($r['ok']){ unset($tg[$u]); lg('telegram sent '.$u); }
    else { $tg[$u]['n']++; lg('telegram failed '.$u.': '.$r['description']); if($tg[$u]['n']>=12||time()-$x['at']>7200) unset($tg[$u]); }
    if($tg) file_put_contents($dir.'/tgqueue.json',json_encode($tg,JSON_UNESCAPED_UNICODE)); else @unlink($dir.'/tgqueue.json');
    if(!$r['ok']&&in_array($r['error_code'],[0,401,403,429],true)) break;   // try again in the next run
    sleep(2);
  }
}
// Headline desk for the newsroom: title, link and time from the public feeds listed in pkg/feeds.json, newest first -> /desk.json. No article text.
$F=json_decode((string)get($raw.'feeds.json'),true)['feeds']??[]; $sf=$dir.'/desk-seen.json'; $S=json_decode((string)@file_get_contents($sf),true)?:[]; $first=!$S; $now=time(); $mh=curl_multi_init(); $H=[]; $st=[]; $nt=[];
foreach(array_slice($F,0,30) as $q) if(strpos($q[1],'https://')===0){ $n=$q[0]; $nt[$n]=($q[2]??'')==='seen'; $c=curl_init($q[1]); curl_setopt_array($c,[CURLOPT_RETURNTRANSFER=>1,CURLOPT_TIMEOUT=>20,CURLOPT_FOLLOWLOCATION=>1,CURLOPT_MAXREDIRS=>4,CURLOPT_PROTOCOLS=>CURLPROTO_HTTPS|CURLPROTO_HTTP,CURLOPT_ENCODING=>'',CURLOPT_USERAGENT=>'PradeshAgendaFeedReader/1.0 (+https://pradeshagenda.com/)']); curl_multi_add_handle($mh,$c); $H[$n]=$c; }
do{ curl_multi_exec($mh,$run); if($run) curl_multi_select($mh,1); }while($run);
libxml_use_internal_errors(true);
foreach($H as $n=>$c){ $k=curl_getinfo($c,CURLINFO_HTTP_CODE); $x=$k===200?@simplexml_load_string((string)curl_multi_getcontent($c),'SimpleXMLElement',LIBXML_NOCDATA|LIBXML_NONET):false; $m=0; $newest=0;
  if($x) foreach(array_slice($x->xpath('//*[local-name()="item" or local-name()="entry" or local-name()="url"]')?:[],0,60) as $i){
    $g=fn($q)=>trim((string)(($i->xpath($q)?:[''])[0]));
    $t=$g('.//*[local-name()="title"]'); $l=$g('./*[local-name()="link" or local-name()="loc"]')?:$g('./*[local-name()="link"]/@href'); $d=strtotime($g('./*[local-name()="pubDate" or local-name()="published" or local-name()="updated"]')?:$g('.//*[local-name()="publication_date"]'))?:0;
    $t=mb_substr(trim(html_entity_decode(strip_tags($t),ENT_QUOTES|ENT_HTML5,'UTF-8')),0,220); if($t===''||strpos($l,'http')!==0) continue; $m++; $newest=max($newest,$d<=$now?$d:0);
    if($nt[$n]) $d=0; $id=md5($l); if(!isset($S[$id])) $S[$id]=['t'=>$t,'l'=>$l,'s'=>$n,'p'=>$d,'f'=>$first?0:$now]; else { $S[$id]['t']=$t; if($nt[$n]&&$S[$id]['p']){ if(!$S[$id]['f']) $S[$id]['f']=min($now,$S[$id]['p']); $S[$id]['p']=0; } }   // f = first seen by us; 0 = was there at the very first run
  }
  $st[$n]=[$k,$m,$newest?gmdate('Y-m-d H:i',$newest+19800):'']; curl_multi_remove_handle($mh,$c); }
if($H){ $age=fn($i)=>$i['f']?:($i['p']&&$i['p']<=$now?$i['p']:0); foreach($S as $id=>$i) if($i['f']?$i['f']<$now-172800:($i['p']<$now-172800)) { if($i['f']||$i['p']) unset($S[$id]); }
  file_put_contents($sf,json_encode($S,JSON_UNESCAPED_UNICODE)); $o=[];
  foreach($S as $i){ $a=$age($i); $old=$i['p']&&$i['p']<$now-43200&&$i['p']<=$now; if($a>$now-43200&&!$old) $o[]=['seen'=>gmdate('Y-m-d H:i',$a+19800),'pub'=>$i['p']?gmdate('Y-m-d H:i',$i['p']+19800):'','src'=>$i['s'],'title'=>$i['t'],'link'=>$i['l']]; }
  usort($o,fn($a,$b)=>strcmp($b['seen'],$a['seen'])); file_put_contents($web.'/desk.tmp',json_encode(['updated'=>gmdate('Y-m-d H:i',$now+19800).' IST','feeds'=>$st,'items'=>array_slice($o,0,600)],JSON_UNESCAPED_UNICODE|JSON_UNESCAPED_SLASHES)); rename($web.'/desk.tmp',$web.'/desk.json'); }
