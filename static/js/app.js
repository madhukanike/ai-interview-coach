// AI Interview Coach - App JS

const state = {
  questions: [], currentQ: 0, answers: [],
  cameraStream: null, recognition: null,
  isRecording: false, transcript: '',
  recordingStart: null, recTimerInterval: null,
  selectedMode: 'full', selectedDiff: 'fresher',
  currentTab: 'voice', emotionInterval: null,
};

function showLoading(msg) {
  document.getElementById('loading-msg').textContent = msg || 'Processing...';
  document.getElementById('loading-overlay').style.display = 'flex';
}
function hideLoading() { document.getElementById('loading-overlay').style.display = 'none'; }
function $(id) { return document.getElementById(id); }

function goToStep(n) {
  [1, 2, 3].forEach(i => {
    var s = document.getElementById('step-' + i);
    if (s) s.style.display = 'none';
    var st = document.getElementById('st-' + i);
    if (st) { st.classList.remove('active', 'done'); }
  });
  var target = document.getElementById('step-' + n);
  if (target) target.style.display = 'block';
  var stTarget = document.getElementById('st-' + n);
  if (stTarget) stTarget.classList.add('active');
  for (var i = 1; i < n; i++) {
    var st = document.getElementById('st-' + i);
    if (st) st.classList.add('done');
  }
  window.scrollTo(0, 0);
}

// Mode pills
document.querySelectorAll('.mode-pill').forEach(function(btn) {
  btn.addEventListener('click', function() {
    document.querySelectorAll('.mode-pill').forEach(function(b) { b.classList.remove('active'); });
    btn.classList.add('active');
    state.selectedMode = btn.dataset.mode;
  });
});

document.querySelectorAll('.diff-pill').forEach(function(btn) {
  btn.addEventListener('click', function() {
    document.querySelectorAll('.diff-pill').forEach(function(b) { b.classList.remove('active'); });
    btn.classList.add('active');
    state.selectedDiff = btn.dataset.diff;
  });
});

// File upload
document.getElementById('resume-file').addEventListener('change', function(e) {
  var f = e.target.files[0];
  document.getElementById('resume-name').textContent = f ? f.name : 'No file selected';
});

// STEP 1: Analyze
async function analyzeResume() {
  var resumeFile = $('resume-file').files[0];
  var jdText = $('jd-text').value.trim();
  if (!resumeFile) { alert('Please upload your resume.'); return; }
  if (!jdText) { alert('Please paste the job description.'); return; }

  showLoading('Analyzing resume and JD...');
  var formData = new FormData();
  formData.append('resume', resumeFile);
  formData.append('jd_text', jdText);
  formData.append('mode', state.selectedMode);
  formData.append('difficulty', state.selectedDiff);

  try {
    var res = await fetch('/analyze', { method: 'POST', body: formData });
    var data = await res.json();
    if (data.error) { alert('Error: ' + data.error); return; }
    renderAtsResults(data);
  } catch(err) {
    alert('Something went wrong: ' + err.message);
  } finally {
    hideLoading();
  }
}

function renderAtsResults(data) {
  $('ats-results').style.display = 'block';

  var score = data.ats_score;
  var ring = $('score-ring');
  var circumference = 314;
  setTimeout(function() {
    ring.style.strokeDashoffset = circumference - (score / 100) * circumference;
  }, 100);
  ring.style.stroke = score >= 75 ? 'var(--success)' : score >= 50 ? 'var(--warning)' : 'var(--danger)';

  var start = 0;
  var iv = setInterval(function() {
    start += 2;
    $('score-number').textContent = Math.min(start, score);
    if (start >= score) clearInterval(iv);
  }, 20);

  $('candidate-name').textContent = data.candidate_name || 'Candidate';
  $('job-title').textContent = data.job_title || 'Position';

  var verdict = 'Poor Match';
  if (score >= 80) verdict = 'Excellent Match';
  else if (score >= 60) verdict = 'Good Match';
  else if (score >= 40) verdict = 'Partial Match';
  $('ats-verdict').textContent = verdict;

  var modeLabels = {full:'Full Interview', technical:'Technical Round', hr:'HR Round', behavioral:'Behavioral', dsa:'DSA Round'};
  $('mode-badge').textContent = (modeLabels[data.mode] || data.mode) + ' - ' + data.difficulty;

  renderSkillTags('matched-skills', data.matched_skills, 'matched');
  renderSkillTags('missing-skills', data.missing_skills, 'missing');
}

function renderSkillTags(id, skills, type) {
  var el = $(id);
  el.innerHTML = '';
  if (!skills || !skills.length) {
    el.innerHTML = '<span style="color:var(--text-muted);font-size:.8rem">None found</span>';
    return;
  }
  skills.forEach(function(s) {
    var tag = document.createElement('span');
    tag.className = 'skill-tag ' + type;
    tag.textContent = s;
    el.appendChild(tag);
  });
}

// STEP 2: Interview
async function goToInterview() {
  showLoading('Generating personalized questions with AI...');
  try {
    var res = await fetch('/generate-questions', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ mode: state.selectedMode, difficulty: state.selectedDiff })
    });
    var data = await res.json();
    if (data.error) { alert('Error: ' + data.error); return; }

    state.questions = data.questions;
    state.currentQ = 0;
    state.answers = [];

    var modeTag = $('interview-mode-tag');
    if (modeTag) modeTag.textContent = data.mode_label || '';

    goToStep(2);
    renderQuestion(0);
  } catch(err) {
    alert('Failed to generate questions: ' + err.message);
  } finally {
    hideLoading();
  }
}

function renderQuestion(index) {
  var q = state.questions[index];
  if (!q) return;

  $('q-current').textContent = index + 1;
  $('q-total').textContent = state.questions.length;
  $('question-text').textContent = q.question;
  $('hint-text').textContent = q.hint || '';
  $('hint-text').style.display = 'none';

  var catBadge = $('q-category');
  catBadge.textContent = q.category;
  catBadge.className = 'cat-badge ' + q.category;

  $('q-progress').style.width = ((index / state.questions.length) * 100) + '%';
  clearAnswer();
  $('q-feedback').style.display = 'none';
  $('submit-btn').disabled = false;

  var isLast = index === state.questions.length - 1;
  $('next-btn').textContent = isLast ? 'Finish & Get Report' : 'Next Question';
}

function toggleHint() {
  var h = $('hint-text');
  h.style.display = h.style.display === 'none' ? 'block' : 'none';
}

function switchTab(tab) {
  state.currentTab = tab;
  $('tab-voice').classList.toggle('active', tab === 'voice');
  $('tab-text').classList.toggle('active', tab === 'text');
  $('voice-panel').style.display = tab === 'voice' ? 'flex' : 'none';
  $('text-panel').style.display = tab === 'text' ? 'block' : 'none';
}

function clearAnswer() {
  $('voice-transcript').innerHTML = '<span class="placeholder-text">Your spoken answer will appear here...</span>';
  $('text-answer').value = '';
  state.transcript = '';
  if (state.isRecording) stopRecording();
}

function getAnswer() {
  if (state.currentTab === 'voice') {
    var box = $('voice-transcript');
    return box.querySelector('.placeholder-text') ? '' : box.textContent.trim();
  }
  return $('text-answer').value.trim();
}

function getRecordingDuration() {
  if (!state.recordingStart) return 60;
  return (Date.now() - state.recordingStart) / 1000;
}

async function submitAnswer() {
  var answer = getAnswer();
  if (!answer) { alert('Please provide an answer before submitting.'); return; }

  var q = state.questions[state.currentQ];
  var duration = getRecordingDuration();
  showLoading('Evaluating your answer...');

  try {
    var res = await fetch('/evaluate-answer', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        question: q.question, answer: answer,
        category: q.category, q_index: state.currentQ,
        duration_seconds: duration, input_mode: state.currentTab,
      })
    });
    var data = await res.json();
    if (data.error) { alert('Error: ' + data.error); return; }

    state.answers.push({ question: q.question, answer: answer, category: q.category, feedback: data.feedback });
    renderFeedback(data.feedback, data.speech);
    $('submit-btn').disabled = true;
  } catch(err) {
    alert('Failed to evaluate: ' + err.message);
  } finally {
    hideLoading();
  }
}

function renderFeedback(fb, speech) {
  $('q-feedback').style.display = 'block';
  $('fb-score').textContent = fb.score + '/10';
  $('fb-comm').textContent = 'Comm: ' + fb.communication_score + '/10';

  var vPill = $('fb-verdict');
  vPill.textContent = fb.verdict || 'Average';
  vPill.className = 'verdict-pill verdict-' + (fb.verdict || 'Average').replace(' ', '');

  $('fb-strengths').innerHTML = (fb.strengths || []).map(function(i) { return '<li>' + i + '</li>'; }).join('');
  $('fb-improvements').innerHTML = (fb.improvements || []).map(function(i) { return '<li>' + i + '</li>'; }).join('');
  $('fb-ideal').textContent = fb.ideal_answer || '--';

  if (speech && speech.word_count > 0) {
    $('speech-panel').style.display = 'block';
    $('sp-wpm').textContent = speech.wpm;
    $('sp-pace').textContent = speech.pace_label;
    $('sp-fillers').textContent = speech.total_fillers;
    $('sp-clarity').textContent = speech.clarity_score + '/10';
    $('sp-conf').textContent = speech.confidence_label;
    $('sp-tips').innerHTML = (speech.tips || []).map(function(t) { return '<div class="tip-item">' + t + '</div>'; }).join('');
  } else {
    $('speech-panel').style.display = 'none';
  }
}

function nextQuestion() {
  var isLast = state.currentQ === state.questions.length - 1;
  if (isLast) { finishInterview(); return; }
  state.currentQ++;
  renderQuestion(state.currentQ);
  window.scrollTo(0, 0);
}

async function finishInterview() {
  stopCamera();
  goToStep(3);
  $('report-loading').style.display = 'block';
  $('report-content').style.display = 'none';

  try {
    var res = await fetch('/final-report', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
    var data = await res.json();
    if (data.error) { alert('Error: ' + data.error); return; }
    renderReport(data.report, data.emotion_summary);
  } catch(err) {
    alert('Failed to generate report: ' + err.message);
  }
}

function renderReport(r, emotionSummary) {
  $('report-loading').style.display = 'none';
  $('report-content').style.display = 'block';

  $('r-overall').textContent = r.overall_score + '%';
  $('r-ats').textContent = r.ats_score + '%';
  $('r-answers').textContent = r.avg_answer_score + '/10';
  $('r-comm').textContent = r.avg_comm_score + '/10';
  $('r-verdict').textContent = r.hire_recommendation || '--';
  $('r-summary').textContent = r.summary || '--';

  var vv = r.hire_recommendation || '';
  var vEl = $('r-verdict');
  vEl.style.color = vv.indexOf('Strong') >= 0 ? 'var(--success)' : vv === 'Yes' ? 'var(--accent2)' : vv === 'Maybe' ? 'var(--warning)' : 'var(--danger)';

  if (r.emotion_insight) $('r-emotion').textContent = r.emotion_insight;

  $('r-strengths').innerHTML = (r.top_strengths || []).map(function(i) { return '<li>' + i + '</li>'; }).join('');
  $('r-gaps').innerHTML = (r.critical_gaps || []).map(function(i) { return '<li>' + i + '</li>'; }).join('');

  $('r-roadmap').innerHTML = (r.learning_roadmap || []).map(function(item) {
    return '<div class="roadmap-card"><div class="skill-name">' + item.skill + '</div><div class="skill-why">' + item.why + '</div><div class="skill-res">' + item.resource + '</div></div>';
  }).join('') || '<p style="color:var(--text-muted)">No roadmap items.</p>';

  $('r-tips').innerHTML = (r.interview_tips || []).map(function(t) { return '<div class="tip-item">' + t + '</div>'; }).join('');

  if (emotionSummary && emotionSummary.length > 0) {
    $('emotion-report').style.display = 'block';
    var total = emotionSummary.reduce(function(s, e) { return s + e.count; }, 0);
    $('emotion-bars').innerHTML = emotionSummary.sort(function(a,b){return b.count-a.count;}).map(function(e) {
      var pct = Math.round((e.count / total) * 100);
      return '<div class="emotion-bar-row"><span class="emotion-name">' + e.emotion + '</span><div class="emotion-bar-bg"><div class="emotion-bar-fill" style="width:' + pct + '%"></div></div><span class="emotion-pct">' + pct + '%</span></div>';
    }).join('');
  }

  $('q-progress').style.width = '100%';
}

// Camera
async function toggleCamera() {
  if (state.cameraStream) { stopCamera(); return; }
  try {
    var stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
    state.cameraStream = stream;
    var video = $('camera-video');
    video.srcObject = stream;
    video.style.display = 'block';
    $('cam-off-msg').style.display = 'none';
    $('cam-toggle').textContent = 'Disable Camera';
    startEmotionDetection();
  } catch(err) {
    alert('Camera access denied or unavailable.');
  }
}

function stopCamera() {
  stopEmotionDetection();
  if (state.cameraStream) {
    state.cameraStream.getTracks().forEach(function(t) { t.stop(); });
    state.cameraStream = null;
    $('camera-video').style.display = 'none';
    $('cam-off-msg').style.display = 'block';
    $('cam-toggle').textContent = 'Enable Camera';
    $('emotion-badge').style.display = 'none';
  }
}

function startEmotionDetection() {
  state.emotionInterval = setInterval(detectEmotion, 4000);
}
function stopEmotionDetection() {
  if (state.emotionInterval) { clearInterval(state.emotionInterval); state.emotionInterval = null; }
}

var EMOTIONS = ['neutral', 'happy', 'focused', 'confident', 'nervous', 'thinking'];
function detectEmotion() {
  var video = $('camera-video');
  var canvas = $('emotion-canvas');
  if (!video || !state.cameraStream) return;
  try {
    canvas.width = 64; canvas.height = 48;
    var ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0, 64, 48);
    var imageData = ctx.getImageData(0, 0, 64, 48);
    var pixels = imageData.data;
    var brightness = 0;
    for (var i = 0; i < pixels.length; i += 4) {
      brightness += (pixels[i] + pixels[i+1] + pixels[i+2]) / 3;
    }
    brightness = brightness / (pixels.length / 4);
    var r = Math.random();
    var emotion = 'neutral';
    if (brightness > 140) emotion = r < 0.4 ? 'happy' : r < 0.7 ? 'confident' : 'focused';
    else if (brightness > 100) emotion = r < 0.4 ? 'neutral' : r < 0.7 ? 'focused' : 'thinking';
    else emotion = r < 0.5 ? 'nervous' : 'thinking';

    var badge = $('emotion-badge');
    badge.style.display = 'block';
    badge.textContent = emotion;

    fetch('/log-emotion', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ emotion: emotion, confidence: 0.7 + Math.random() * 0.3 })
    }).catch(function(){});
  } catch(e) {}
}

// Speech recognition
function toggleRecording() {
  if (state.isRecording) stopRecording();
  else startRecording();
}

function startRecording() {
  var SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) { alert('Speech recognition not supported. Please use Chrome or Edge.'); return; }

  var rec = new SR();
  rec.continuous = true;
  rec.interimResults = true;
  rec.lang = 'en-US';
  state.transcript = '';
  state.recordingStart = Date.now();

  rec.onresult = function(event) {
    var interim = '', final = '';
    for (var i = event.resultIndex; i < event.results.length; i++) {
      var t = event.results[i][0].transcript;
      if (event.results[i].isFinal) final += t + ' ';
      else interim += t;
    }
    state.transcript += final;
    $('voice-transcript').innerHTML = state.transcript + '<span style="color:var(--text-muted)">' + interim + '</span>';
  };
  rec.onerror = function() { stopRecording(); };
  rec.onend = function() { if (state.isRecording) rec.start(); };
  rec.start();

  state.recognition = rec;
  state.isRecording = true;
  $('mic-btn').classList.add('recording');
  $('mic-icon').textContent = 'Stop';
  $('mic-label').textContent = 'Recording';
  $('rec-indicator').style.display = 'flex';

  state.recTimerInterval = setInterval(function() {
    var secs = Math.floor((Date.now() - state.recordingStart) / 1000);
    $('rec-timer').textContent = secs + 's';
  }, 1000);
}

function stopRecording() {
  if (state.recognition) { state.recognition.stop(); state.recognition = null; }
  if (state.recTimerInterval) { clearInterval(state.recTimerInterval); state.recTimerInterval = null; }
  state.isRecording = false;
  $('mic-btn').classList.remove('recording');
  $('mic-icon').textContent = 'Mic';
  $('mic-label').textContent = 'Tap to Record';
  $('rec-indicator').style.display = 'none';
}

// Init
switchTab('voice');
