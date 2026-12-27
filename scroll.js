// Marks the sidebar box of the task you are looking at
clearInterval(window.taskTimer);
window.taskTimer = setInterval(() => {
  let active = 1;
  for (let i = 1; i <= 15; i++) {
    const heading = document.getElementById("task-" + i);
    if (heading && heading.getBoundingClientRect().top < 200) active = i;
  }
  for (let i = 1; i <= 15; i++) {
    const link = document.querySelector('[data-testid="stSidebar"] a[href="#task-' + i + '"]');
    if (!link) continue;
    link.classList.toggle("on", i === active);
    if (i === active && window.lastTask !== i) {
      window.lastTask = i;
      link.scrollIntoView({block: "nearest"});
    }
  }
}, 300);
