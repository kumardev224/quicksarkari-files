<?php
header('Content-Type: application/xml; charset=utf-8');header('Cache-Control: max-age=300');
$n=json_decode((string)@file_get_contents(__DIR__.'/news.json'),true)?:[];$x=fn($s)=>htmlspecialchars($s,ENT_XML1|ENT_QUOTES,'UTF-8');
echo '<?xml version="1.0" encoding="UTF-8"?>',"\n",'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">';
foreach($n as $p){if($p['s']<time()-172800)continue;echo '<url><loc>',$x($p['u']),'</loc><news:news><news:publication><news:name>प्रदेश एजेंडा</news:name><news:language>hi</news:language></news:publication><news:publication_date>',$x($p['d']),'</news:publication_date><news:title>',$x($p['t']),'</news:title></news:news></url>';}
echo '</urlset>';
