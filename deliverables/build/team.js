// Team shown on every deliverable. The data lives in team.json so the Python builders share it.
const team = require('./team.json');
module.exports = { GROUP: team.group, LEADER: team.leader, MEMBERS: team.members };
