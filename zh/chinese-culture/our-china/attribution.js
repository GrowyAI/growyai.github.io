(function () {
  'use strict';

  var DATA = window.OUR_CHINA_DATA;
  var body = document.getElementById('attrTableBody');

  var backTop = document.getElementById('backTop');
  if (backTop) {
    backTop.textContent = '← 返回';
    backTop.addEventListener('click', function () {
      if (window.history && window.history.length > 1) window.history.back();
      else window.location.href = 'index.html';
    });
  }
  if (!DATA || !DATA.items) {
    body.textContent = '数据未加载，请先运行 python build_data.py';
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

  DATA.items.forEach(function (item, index) {
    var tr = document.createElement('tr');
    tr.appendChild(cell(String(index + 1)));

    var name = cell(item.name_zh, 'name');
    var sub = document.createElement('small');
    sub.textContent = item.name_en;
    name.appendChild(sub);
    tr.appendChild(name);

    var source = cell('');
    source.appendChild(link(item.image.page_url, item.image.commons_file));
    source.appendChild(document.createElement('br'));
    source.appendChild(link(item.image.original_url, '原图 ↗'));
    tr.appendChild(source);

    tr.appendChild(cell(item.image.author));

    var license = cell('');
    license.appendChild(link(item.image.license_url, item.image.license));
    tr.appendChild(license);

    var changes = cell(item.image.modified);
    var verified = document.createElement('small');
    verified.textContent = '核验：' + item.image.verified_on;
    changes.appendChild(verified);
    tr.appendChild(changes);

    body.appendChild(tr);
  });
})();
