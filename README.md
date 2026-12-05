# Harfang for Home Assistant

Shows in Home Assistant what [Harfang](https://github.com/gharl77/harfang), a self-hosted webmail, knows about your day:
unread email, unread email from senders you follow, today's events and tasks. No YAML: you add it from the Home
Assistant interface with Harfang's address and a token.

*En français plus bas.*

## What you need

- Harfang **2026.12.10** or later, with local accounts.
- Your mail accounts “listened to” in Harfang: **Settings → Mail accounts → Notify me of new mail on this account while
  Harfang is closed**. Only those count.

## Install

1. In Home Assistant, open **Settings → Marketplace** (HACS before 2026.11), then the menu **⋮ → Custom repositories**.
2. Add `https://github.com/gharl77/harfang-homeassistant`, type **Integration**.
3. Find **Harfang** in the Marketplace, download it, then restart Home Assistant.

## Set up

1. In Harfang, open **Settings → Home Assistant** and click **Create a token**. Copy it: it is shown only once.
2. In Home Assistant, **Settings → Devices & services → Add integration → Harfang**.
3. Enter Harfang's address and the token. Harfang is read once to check them before anything is kept.

If Home Assistant cannot reach Harfang's public address (for example when the name leads to a Tailscale address),
use Harfang's address on your local network, with its port: `http://192.0.2.20:8780`.

To change the address or the token later: the integration's menu, **Reconfigure**. If the token is replaced or removed
in Harfang, Home Assistant asks for the new one.

## Sensors

Read once a minute.

| Sensor | What it gives |
|---|---|
| Unread emails | Unread emails; attributes: per account, and the latest one (sender and subject, if allowed in Harfang) |
| Unread from followed senders | Unread emails from the addresses or domains listed in Harfang (**Settings → Home Assistant → Followed senders**) |
| Events today | Today's events |
| Next event | When the next event starts; attributes: its end, and its title if allowed in Harfang |
| Tasks due, Overdue tasks | Tasks due today or late |
| To-do emails | “To do” emails due today or late |
| Follow-ups | Sent emails still waiting for a reply |
| Accounts not listened to, Day read at | Diagnostics |

By default Home Assistant only gets numbers. In Harfang, **Show senders, subjects and titles** adds the sender and subject
of the latest unread email and the title of the next event.

Example: a notification when an email arrives from a followed sender (a parcel notice, a bill):

```yaml
triggers:
  - trigger: state
    entity_id: sensor.harfang_unread_from_followed_senders  # the entity id shown in Settings → Entities
conditions:
  - condition: template
    value_template: "{{ trigger.to_state.state | int(0) > trigger.from_state.state | int(0) }}"
actions:
  - action: notify.notify
    data:
      message: "New email from a followed sender"
```

---

# Harfang pour Home Assistant

Montre dans Home Assistant ce que [Harfang](https://github.com/gharl77/harfang), un courriel auto-hébergé, sait de votre
journée : courriels non lus, non-lus des expéditeurs que vous suivez, événements et tâches du jour. Sans YAML : on l'ajoute
depuis l'interface de Home Assistant, avec l'adresse de Harfang et un jeton.

## Ce qu'il faut

- Harfang **2026.12.10** ou plus récent, avec des comptes locaux.
- Vos comptes « à l'écoute » dans Harfang : **Paramètres → Comptes de courriel → Me prévenir des nouveaux courriels de ce
  compte quand Harfang est fermé**. Seuls ceux-là comptent.

## Installer

1. Dans Home Assistant, ouvrez **Paramètres → Marketplace** (HACS avant 2026.11), puis le menu **⋮ → Dépôts personnalisés**.
2. Ajoutez `https://github.com/gharl77/harfang-homeassistant`, type **Intégration**.
3. Cherchez **Harfang** dans le Marketplace, téléchargez-le, puis redémarrez Home Assistant.

## Régler

1. Dans Harfang, ouvrez **Paramètres → Home Assistant** et cliquez sur **Créer un jeton**. Copiez-le : il n'est montré
   qu'une fois.
2. Dans Home Assistant, **Paramètres → Appareils et services → Ajouter une intégration → Harfang**.
3. Entrez l'adresse de Harfang et le jeton. Harfang est lu une fois pour les vérifier avant que rien ne soit gardé.

Si Home Assistant ne joint pas l'adresse publique de Harfang (par exemple quand le nom mène à une adresse Tailscale),
mettez l'adresse de Harfang sur votre réseau local, avec son port : `http://192.0.2.20:8780`.

Pour changer l'adresse ou le jeton plus tard : le menu de l'intégration, **Reconfigurer**. Si le jeton est remplacé ou
retiré dans Harfang, Home Assistant demande le nouveau.

## Capteurs

Lus une fois la minute : courriels non lus (par compte en attribut), non-lus des expéditeurs suivis, événements
aujourd'hui, prochain événement, tâches dues et en retard, messages à faire, relances ; et, en diagnostic, les comptes pas
à l'écoute et l'heure où la journée a été lue. D'ordinaire, Home Assistant ne reçoit que des nombres ; dans Harfang,
**Montrer qui écrit, les objets et les titres** ajoute l'expéditeur et l'objet du dernier non-lu, et le titre du
prochain événement.

## License · Licence

MIT
