(function () {
  'use strict';

  var DATA = window.OUR_CHINA_DATA;
  var body = document.getElementById('attrTableBody');

  var backTop = document.getElementById('backTop');
  if (backTop) {
    backTop.textContent = '←';
    backTop.setAttribute('aria-label', '返回上一级');
    backTop.addEventListener('click', function () {
      if (window.history && window.history.length > 1) window.history.back();
      else window.location.href = 'index.html';
    });
  }
  if (!DATA || !DATA.items) {
    body.textContent = '图片信息暂时无法显示，请稍后重试。';
    return;
  }

  function cell(text, className) {
    var td = document.createElement('td');
    if (className) td.className = className;
    td.textContent = text;
    return td;
  }

  function link(url, label) {
    var a = document.createElement('a');
    a.href = url;
    a.textContent = label;
    a.target = '_blank';
    a.rel = 'noopener';
    return a;
  }

  var rowNo = 0;
  DATA.items.forEach(function (item) {
    var images = [item.image].concat(item.images || []);
    images.forEach(function (image, imgIdx) {
      rowNo += 1;
      var tr = document.createElement('tr');
      tr.appendChild(cell(String(rowNo)));

      var name = cell(item.name_zh, 'name');
      var sub = document.createElement('small');
      sub.textContent = item.name_en + (images.length > 1 ? ' · 图' + (imgIdx + 1) : '');
      name.appendChild(sub);
      tr.appendChild(name);

      var source = cell('');
      source.appendChild(link(image.page_url, '文件页 ↗'));
      source.appendChild(document.createElement('br'));
      source.appendChild(link(image.original_url, '原图 ↗'));
      tr.appendChild(source);

      tr.appendChild(cell(image.author));

      var license = cell('');
      license.appendChild(link(image.license_url, image.license));
      var rights = image.rights;
      if (rights && rights.status === 'attribution') {
        var tagA = document.createElement('small');
        tagA.className = 'rights-tag rights-attribution';
        tagA.textContent = '商用需署名';
        license.appendChild(document.createElement('br'));
        license.appendChild(tagA);
      } else if (rights && rights.status === 'review') {
        var tagR = document.createElement('small');
        tagR.className = 'rights-tag rights-review';
        tagR.textContent = '商用前须复核';
        license.appendChild(document.createElement('br'));
        license.appendChild(tagR);
      }
      tr.appendChild(license);

      var changes = cell(image.modified);
      var verified = document.createElement('small');
      verified.textContent = '更新：' + image.verified_on;
      changes.appendChild(verified);
      tr.appendChild(changes);

      body.appendChild(tr);
    });
  });
})();
