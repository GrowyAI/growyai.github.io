(function () {
  'use strict';

  // 逐字时间戳，单位 ms；marks[i] = [第 i 个字/标点开始, 结束]
  // 来源：zh/chinese-culture/poetry-recite/data/audio_manifest.json
  var DATA = {
    feng: {
      lines: [
        [[23,383],[383,592],[592,801],[801,1126],[1126,1346],[1346,1578],[1578,2136],[2136,2472],[2472,2798],[2798,2983],[2983,3320],[3320,3390]],
        [[92,510],[510,754],[754,1021],[1021,1323],[1323,1555],[1555,1811],[1811,2333],[2333,2670],[2670,3076],[3076,3343],[3343,3750],[3750,3808]]
      ]
    },
    yuanri: {
      lines: [
        [[23,359],[359,510],[510,743],[743,1010],[1010,1648],[1648,1927],[1927,2263],[2263,2542],[2542,3146],[3146,3541],[3541,3900],[3900,4249],[4249,4632],[4632,4876],[4876,5108],[5108,5236]],
        [[23,325],[325,510],[510,743],[743,1021],[1021,1277],[1277,1544],[1544,1729],[1729,1973],[1973,2600],[2600,2867],[2867,3204],[3204,3552],[3552,3808],[3808,4144],[4144,4539],[4539,4585]]
      ]
    },
    cunju: {
      lines: [
        [[58,510],[510,893],[893,1219],[1219,1497],[1497,1799],[1799,1973],[1973,2298],[2298,2554],[2554,3215],[3215,3448],[3448,3657],[3657,3900],[3900,4121],[4121,4376],[4376,4678],[4678,4748]],
        [[58,325],[325,568],[568,835],[835,1149],[1149,1358],[1358,1532],[1532,1869],[1869,2124],[2124,2728],[2728,3030],[3030,3355],[3355,3680],[3680,4179],[4179,4435],[4435,4702],[4702,4829]]
      ]
    },
    chilege: {
      lines: [
        [[34,359],[359,522],[522,824],[824,1056],[1056,1509],[1509,1822],[1822,2205],[2205,2298]],
        [[23,371],[371,696],[696,963],[963,1253],[1253,1509],[1509,2089],[2089,2438],[2438,2867],[2867,3227],[3227,3297]],
        [[23,325],[325,638],[638,952],[952,1195],[1195,1509],[1509,1741],[1741,2078],[2078,2321],[2321,2844],[2844,3134],[3134,3529],[3529,3750],[3750,4017],[4017,4330],[4330,4678],[4678,4736]]
      ]
    }
  };

  function Player(poem, base) {
    this.data = DATA[poem];
    this.base = base;
    this.audio = null;
    this.timer = null;
  }

  Player.prototype.stop = function () {
    if (this.timer) { clearTimeout(this.timer); this.timer = null; }
    if (this.audio) {
      try { this.audio.pause(); } catch (e) {}
      this.audio = null;
    }
  };

  Player.prototype._playRange = function (file, startSec, endSec, done) {
    this.stop();
    var self = this;
    var a = new Audio(this.base + file);
    var started = false, finished = false;
    a.preload = 'auto';
    this.audio = a;

    function finish() {
      if (finished) return;
      finished = true;
      if (self.audio === a) self.stop();
      if (done) done();
    }
    function begin() {
      if (started || finished || self.audio !== a) return;
      started = true;
      try { a.currentTime = startSec; } catch (e) {}
      var p = a.play();
      if (p && p.catch) p.catch(finish);
      // 兜底：播放卡顿时仍必须在合理时间内结束，避免音频悬挂
      self.timer = setTimeout(finish, Math.max(300, (endSec - startSec) * 1000 + 1200));
    }
    function checkEnd() {
      if (!finished && a.currentTime >= endSec - 0.012) finish();
    }

    a.addEventListener('loadedmetadata', begin, { once: true });
    a.addEventListener('canplay', begin, { once: true });
    a.addEventListener('timeupdate', checkEnd);
    a.addEventListener('error', finish, { once: true });
    a.addEventListener('ended', finish, { once: true });
    a.load();
    setTimeout(begin, 600);
  };

  // line: repo 中的句索引；from/to: 字符起止（含标点，对应 marks 下标）
  Player.prototype.playLine = function (line, from, to, done) {
    var marks = this.data && this.data.lines[line];
    if (!marks || from < 0 || to >= marks.length || from > to) return;
    this._playRange('line' + line + '.mp3', marks[from][0] / 1000, marks[to][1] / 1000, done);
  };

  Player.prototype.playIntro = function (done) {
    this.stop();
    var self = this;
    var a = new Audio(this.base + 'intro.mp3');
    var finished = false;
    a.preload = 'auto';
    this.audio = a;
    function finish() {
      if (finished) return;
      finished = true;
      if (self.audio === a) self.stop();
      if (done) done();
    }
    a.addEventListener('ended', finish, { once: true });
    a.addEventListener('error', finish, { once: true });
    var p = a.play();
    if (p && p.catch) p.catch(finish);
  };

  window.PoemAudioData = DATA;
  window.PoemAudioPlayer = Player;
})();
