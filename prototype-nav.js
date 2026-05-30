// prototype-nav.js — 自动注入到 prototype.html
//
// 原型作者正常写链接即可，无需感知此脚本：
//   <a href="../login/prototype.html">去登录</a>
//   <a href="../../auth/login/prototype.html">去登录</a>
//
// 单独打开 prototype.html 时：链接正常跳转（所见即所得）
// 在 viewer iframe 中打开时：拦截跳转，通知 viewer 同步切换原型+文档
//
// 额外支持：
//   <button data-nav="auth/login">去登录</button>
//   navigateTo('auth/login')

(function(){
  var PAGE_PREFIX = 'pages/';

  function resolvePagePath(fromPath, href){
    if(href.indexOf('://') !== -1 || href.startsWith('http:') || href.startsWith('https:')) return null;

    var base = fromPath;
    var parts = href.split('/');
    for(var i = 0; i < parts.length; i++){
      if(parts[i] === '..'){
        base = base.substring(0, base.lastIndexOf('/'));
        if(!base) base = '';
      } else if(parts[i] && parts[i] !== '.'){
        base = base ? base + '/' + parts[i] : parts[i];
      }
    }

    if(base.endsWith('/prototype.html')){
      base = base.replace(/\/prototype\.html$/, '');
    }
    return base || null;
  }

  function navigateTo(path){
    if(window.parent && window.parent !== window){
      window.parent.postMessage({type:'proto-nav', path: path}, '*');
    }
  }
  window.navigateTo = navigateTo;

  var inViewer = (window.parent && window.parent !== window);

  var currentRelPath = '';
  if(inViewer){
    var src = '';
    try{ src = window.frameElement.src || ''; }catch(e){}
    var idx = src.indexOf(PAGE_PREFIX);
    if(idx !== -1){
      var after = src.substring(idx + PAGE_PREFIX.length);
      var slashPos = after.lastIndexOf('/');
      currentRelPath = slashPos !== -1 ? after.substring(0, slashPos) : '';
    }
  }

  document.addEventListener('click', function(e){
    var a = e.target.closest('a[href]');
    if(a){
      var href = a.getAttribute('href');
      if(href && currentRelPath && inViewer){
        var resolved = resolvePagePath(currentRelPath, href);
        if(resolved){
          e.preventDefault();
          navigateTo(resolved);
          return;
        }
      }
    }

    var el = e.target.closest('[data-nav]');
    if(el && inViewer){
      e.preventDefault();
      navigateTo(el.getAttribute('data-nav'));
    }
  });
})();
