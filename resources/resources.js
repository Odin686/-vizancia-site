(function(){
  'use strict';

  var progress=document.querySelector('[data-reading-progress]');
  if(progress){
    var updateProgress=function(){
      var height=document.documentElement.scrollHeight-window.innerHeight;
      var percent=height>0?Math.min(100,Math.max(0,(window.scrollY/height)*100)):0;
      progress.style.width=percent+'%';
    };
    document.addEventListener('scroll',updateProgress,{passive:true});
    updateProgress();
  }

  // Navigation stays visible when scripts are disabled.
  const menu = document.getElementById('proMenu');
  const nav = document.getElementById('proNav');
  if (menu && nav) {
    document.documentElement.classList.add('js');
    function showMenu(open) {
      menu.setAttribute('aria-expanded', String(open));
      menu.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
      nav.classList.toggle('open', open);
    }
    menu.addEventListener('click', () => showMenu(menu.getAttribute('aria-expanded') !== 'true'));
    nav.addEventListener('click', () => showMenu(false));
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
        showMenu(false);
        menu.focus();
      }
    });
  }

  const filters = document.querySelectorAll('[data-resource-filter]');
  if (filters.length) {
    const cards = document.querySelectorAll('[data-resource-card]');
    function showTopic(topic) {
      filters.forEach(button => {
        button.setAttribute('aria-pressed', String(button.dataset.resourceFilter === topic));
      });
      cards.forEach(card => {
        card.hidden = topic !== 'all' && !card.dataset.topics.split(' ').includes(topic);
      });
    }
    function matchAnchor() {
      showTopic(location.hash === '#research' ? 'research' : 'all');
    }
    filters.forEach(button => button.addEventListener('click', () => {
      const topic = button.dataset.resourceFilter;
      showTopic(topic);
      // Keep the research deep link shareable without jumping as filters change.
      if (topic === 'research' || location.hash === '#research') {
        const url = new URL(location.href);
        url.hash = topic === 'research' ? 'research' : '';
        history.replaceState(history.state, '', url);
      }
    }));
    window.addEventListener('hashchange', matchAnchor);
    matchAnchor();
  }

  var tocLinks=document.querySelectorAll('.article-toc a');
  var headings=document.querySelectorAll('.article-body h2[id]');
  if(tocLinks.length&&headings.length&&'IntersectionObserver' in window){
    var headingObserver=new IntersectionObserver(function(entries){
      entries.forEach(function(entry){
        if(entry.isIntersecting){tocLinks.forEach(function(link){link.classList.toggle('active',link.getAttribute('href')==='#'+entry.target.id);});}
      });
    },{rootMargin:'-25% 0px -65% 0px'});
    headings.forEach(function(heading){headingObserver.observe(heading);});
  }
}());
