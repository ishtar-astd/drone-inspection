import MQTT from 'mqtt';

const connectToMQTT = (options) => {
  const client = MQTT.connect(options.url, options);
  client.on('connect', () => console.log('Connected to MQTT broker'));
  client.on('error', (err) => console.error('MQTT error:', err));
  client.on('message', (topic, message) => {
    console.log(`Received message on topic ${topic}:`, message.toString());
  });
  return client;
};

export default {
  connect: connectToMQTT,
};