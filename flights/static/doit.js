const airportTimeZones = {
  "NZNE": "Pacific/Auckland",       // nzst utc +12
  "NZRO": "Pacific/Auckland",       // nzst utc +12
  "NZGB": "Pacific/Auckland",       // nzst utc +12
  "NZTL": "Pacific/Auckland",       // nzst utc +12
  "NZCI": "Pacific/Chatham",        // chatham utc +12;45
  "YMML": "Australia/Melbourne",    // aest utc +10
};

function convertUTCToLocalTime(utcTime, airportCode) {  // function, param gets the utc string and airport code
  const tz = airportTimeZones[airportCode] || "UTC";  // tz = airport code given, if can't find goes back to utc
  const date = new Date(utcTime); // creates object
  return date.toLocaleString("en-NZ", { // returns the date in human readable format
    timeZone: tz,
    year: "numeric",
    month: "long",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit", // 00
    hour12: true, // 12pm format
  });
}

window.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.dep-time').forEach(td => {  // dep-time class queries all
    const utc = td.dataset.utc; // td get value from html e.g the time in UTC from django table
    const airport = td.dataset.airport; // same for airport
    if (utc && airport) { // if both good,
      td.textContent = convertUTCToLocalTime(utc, airport); // calls convertutctolocaltime, stringify and replaces <td> with format string
    }
  });

  document.querySelectorAll('.arr-time').forEach(td => { // same down here
    const utc = td.dataset.utc;
    const airport = td.dataset.airport;
    if (utc && airport) {
      td.textContent = convertUTCToLocalTime(utc, airport);
    }
  });
});

