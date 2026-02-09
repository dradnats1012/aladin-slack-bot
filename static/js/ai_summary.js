document.getElementById('aiSummaryBtn').addEventListener('click', function() {
    const btn = this;
    const resultDiv = document.getElementById('aiSummaryResult');
    const contentDiv = document.getElementById('aiSummaryContent');

    btn.disabled = true;
    btn.innerHTML = '<span class="spinner-border spinner-border-sm"></span> 분석 중...';
    resultDiv.style.display = 'none';

    fetch('/ai/summary', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            title: btn.dataset.title,
            author: btn.dataset.author
        })
    })
    .then(r => r.json())
    .then(data => {
        if (data.error) {
            contentDiv.innerHTML = '<p class="text-danger">' + data.error + '</p>';
        } else {
            contentDiv.innerHTML = data.summary
                .replace(/\*\*(.+?)\*\*/g, '<b>$1</b>')
                .replace(/\n/g, '<br>');
        }
        resultDiv.style.display = 'block';
        resultDiv.scrollIntoView({behavior: 'smooth', block: 'center'});
        btn.disabled = false;
        btn.innerHTML = '<i class="bi bi-stars"></i> AI 요약';
    })
    .catch(() => {
        contentDiv.innerHTML = '<p class="text-danger">요청에 실패했습니다.</p>';
        resultDiv.style.display = 'block';
        btn.disabled = false;
        btn.innerHTML = '<i class="bi bi-stars"></i> AI 요약';
    });
});
