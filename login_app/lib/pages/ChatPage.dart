import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'package:intl/intl.dart';
import 'package:ChatMPA/pages/login_page.dart';
import 'package:ChatMPA/pages/config.dart';
import 'dart:ui' as ui;
import 'package:url_launcher/url_launcher.dart';
import 'package:flutter_linkify/flutter_linkify.dart';

class ChatPage extends StatefulWidget {
  final String nomUtilisateur;
  final String idUtilisateur;

  const ChatPage({
    Key? key,
    required this.nomUtilisateur,
    required this.idUtilisateur,
  }) : super(key: key);

  @override
  _ChatPageState createState() => _ChatPageState();
}

class _ChatPageState extends State<ChatPage>
    with SingleTickerProviderStateMixin {
  late TabController _tabController;

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 2, vsync: this);
  }

  @override
  void dispose() {
    _tabController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text(
          'Chatbot',
          style: TextStyle(fontWeight: FontWeight.bold),
        ),
        backgroundColor: const Color.fromARGB(255, 226, 54, 54),
        centerTitle: true,
        elevation: 4,
        bottom: TabBar(
          controller: _tabController,
          tabs: const [
            Tab(icon: Icon(Icons.chat)),
            Tab(icon: Icon(Icons.history)),
          ],
        ),
      ),
      drawer: NavigationDrawer(nomUtilisateur: widget.nomUtilisateur),
      body: TabBarView(
        controller: _tabController,
        children: [
          RealTimeChatTab(
            nomUtilisateur: widget.nomUtilisateur,
            idUtilisateur: widget.idUtilisateur,
          ),
          HistoryTab(
            nomUtilisateur: widget.nomUtilisateur,
            idUtilisateur: widget.idUtilisateur,
          ),
        ],
      ),
    );
  }
}

class ExpandableText extends StatefulWidget {
  final String text;
  final int trimLines;

  const ExpandableText({Key? key, required this.text, this.trimLines = 3})
    : super(key: key);

  @override
  _ExpandableTextState createState() => _ExpandableTextState();
}

class _ExpandableTextState extends State<ExpandableText> {
  bool _readMore = true;
  bool _isOverflowing = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    WidgetsBinding.instance.addPostFrameCallback((_) => _checkOverflow());
  }

  void _checkOverflow() {
    final textPainter = TextPainter(
      text: TextSpan(
        text: widget.text,
        style: DefaultTextStyle.of(context).style,
      ),
      maxLines: widget.trimLines,
      textDirection: ui.TextDirection.ltr,
    );

    textPainter.layout(maxWidth: MediaQuery.of(context).size.width);

    if (textPainter.didExceedMaxLines != _isOverflowing) {
      setState(() {
        _isOverflowing = textPainter.didExceedMaxLines;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          widget.text,
          maxLines: _readMore ? widget.trimLines : null,
          overflow: _readMore ? TextOverflow.ellipsis : TextOverflow.visible,
        ),
        if (_isOverflowing)
          GestureDetector(
            onTap: () {
              setState(() {
                _readMore = !_readMore;
              });
            },
            child: Padding(
              padding: const EdgeInsets.only(top: 4.0),
              child: Text(
                _readMore ? 'Afficher plus...' : 'Afficher moins...',
                style: const TextStyle(
                  color: Colors.blue,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ),
          ),
      ],
    );
  }
}

class RealTimeChatTab extends StatefulWidget {
  final String nomUtilisateur;
  final String idUtilisateur;

  const RealTimeChatTab({
    Key? key,
    required this.nomUtilisateur,
    required this.idUtilisateur,
  }) : super(key: key);

  @override
  _RealTimeChatTabState createState() => _RealTimeChatTabState();
}

class _RealTimeChatTabState extends State<RealTimeChatTab> {
  final TextEditingController _controller = TextEditingController();
  final ScrollController _scrollController = ScrollController();
  List<ChatMessage> messages = [];
  bool isLoading = false;
  bool isBotTyping = false;

  @override
  void initState() {
    super.initState();
    _loadMessages();
  }

  Future<void> _loadMessages() async {
    try {
      final response = await http.get(
        Uri.parse('http://$serverIp:8000/chat/${widget.idUtilisateur}'),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        final List<ChatMessage> loadedMessages = [];

        for (var discussion in data['discussions']) {
          for (var msg in discussion['messages']) {
            loadedMessages.addAll([
              ChatMessage(
                sender: widget.nomUtilisateur,
                content: msg['question'],
                timestamp: DateTime.parse(msg['date']),
              ),
              ChatMessage(
                sender: 'chatbot',
                content: msg['reponse'],
                timestamp: DateTime.parse(msg['date']),
              ),
            ]);
          }
        }

        setState(() => messages = loadedMessages);
        _scrollToBottom();
      }
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Erreur de chargement des messages')),
      );
    }
  }

  void _scrollToBottom() {
    if (_scrollController.hasClients) {
      _scrollController.animateTo(
        _scrollController.position.maxScrollExtent,
        duration: const Duration(milliseconds: 300),
        curve: Curves.easeOut,
      );
    }
  }

  Future<void> _sendMessage(String userInput) async {
    if (userInput.isEmpty) return;

    setState(() {
      isLoading = true;
      messages.add(
        ChatMessage(
          sender: widget.nomUtilisateur,
          content: userInput,
          timestamp: DateTime.now(),
        ),
      );
      isBotTyping = true;
    });

    try {
      final response = await http.post(
        Uri.parse(
          'http://$serverIp:8000/chat/chat/${Uri.encodeComponent(userInput)}?user_id=${widget.idUtilisateur}',
        ),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        setState(() {
          messages.add(
            ChatMessage(
              sender: 'chatbot',
              content: data['response'],
              timestamp: DateTime.parse(data['timestamp']),
            ),
          );
        });
      }
    } catch (e) {
      setState(() {
        messages.add(
          ChatMessage(
            sender: 'chatbot',
            content: 'Service temporairement indisponible',
            timestamp: DateTime.now(),
          ),
        );
      });
    } finally {
      setState(() {
        isLoading = false;
        isBotTyping = false;
        _controller.clear();
      });
      WidgetsBinding.instance.addPostFrameCallback((_) => _scrollToBottom());
    }
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Expanded(
          child: ListView.builder(
            controller: _scrollController,
            padding: const EdgeInsets.all(16),
            itemCount: messages.length + (isBotTyping ? 1 : 0),
            itemBuilder: (context, index) {
              if (isBotTyping && index == messages.length) {
                return const Align(
                  alignment: Alignment.centerLeft,
                  child: Padding(
                    padding: EdgeInsets.all(8.0),
                    child: CircularProgressIndicator(),
                  ),
                );
              }

              final message = messages[index];
              return ChatBubble(
                text: message.content,
                isMe: message.sender == widget.nomUtilisateur,
                timestamp: message.timestamp,
              );
            },
          ),
        ),
        _buildInputArea(),
      ],
    );
  }

  Widget _buildInputArea() {
    return Padding(
      padding: const EdgeInsets.all(8.0),
      child: Row(
        children: [
          Expanded(
            child: TextField(
              controller: _controller,
              decoration: InputDecoration(
                hintText: 'Tapez votre message...',
                border: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(20),
                ),
              ),
            ),
          ),
          IconButton(
            icon: const Icon(Icons.send),
            onPressed: isLoading ? null : () => _sendMessage(_controller.text),
          ),
        ],
      ),
    );
  }
}

class HistoryTab extends StatefulWidget {
  final String nomUtilisateur;
  final String idUtilisateur;

  const HistoryTab({
    required this.nomUtilisateur,
    required this.idUtilisateur,
    Key? key,
  }) : super(key: key);

  @override
  _HistoryTabState createState() => _HistoryTabState();
}

class _HistoryTabState extends State<HistoryTab> {
  final ScrollController _scrollController = ScrollController();
  List<Discussion> _discussions = [];
  int _currentPage = 1;
  bool _hasMore = true;
  bool _isLoading = false;

  @override
  void initState() {
    super.initState();
    _fetchDiscussions();
    _scrollController.addListener(_scrollListener);
  }

  void _scrollListener() {
    if (_scrollController.position.pixels ==
            _scrollController.position.maxScrollExtent &&
        _hasMore &&
        !_isLoading) {
      _fetchDiscussions();
    }
  }

  Future<void> _fetchDiscussions() async {
    setState(() => _isLoading = true);

    try {
      final response = await http.get(
        Uri.parse(
          'http://$serverIp:8000/chat/${widget.idUtilisateur}?page=$_currentPage',
        ),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        setState(() {
          _discussions.addAll(
            data['discussions']
                .map((json) => Discussion.fromJson(json))
                .toList(),
          );
          _hasMore = data['has_more'];
          _currentPage++;
        });
      }
    } catch (e) {
      ScaffoldMessenger.of(
        context,
      ).showSnackBar(const SnackBar(content: Text('Erreur de chargement')));
    } finally {
      setState(() => _isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return RefreshIndicator(
      onRefresh: _fetchDiscussions,
      child: ListView.builder(
        controller: _scrollController,
        itemCount: _discussions.length + (_hasMore ? 1 : 0),
        itemBuilder: (context, index) {
          if (index >= _discussions.length) {
            return const Center(child: CircularProgressIndicator());
          }
          return DiscussionTile(discussion: _discussions[index]);
        },
      ),
    );
  }
}

class DiscussionTile extends StatelessWidget {
  final Discussion discussion;

  const DiscussionTile({Key? key, required this.discussion}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return Card(
      margin: const EdgeInsets.all(8),
      child: ExpansionTile(
        title: Text(
          'Discussion ${discussion.id}',
          style: const TextStyle(fontWeight: FontWeight.bold),
        ),
        subtitle: Text(
          DateFormat('dd/MM/yyyy HH:mm').format(discussion.dateCreation),
        ),
        children:
            discussion.messages.map((message) {
              return Padding(
                padding: const EdgeInsets.all(8.0),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    ListTile(title: Text('Question: ${message.question}')),
                    ListTile(title: Text('Réponse: ${message.reponse}')),
                    Text(
                      DateFormat('HH:mm').format(message.date),
                      style: const TextStyle(color: Colors.grey),
                    ),
                    const Divider(),
                  ],
                ),
              );
            }).toList(),
      ),
    );
  }
}

class ChatMessage {
  final String sender;
  final String content;
  final DateTime timestamp;

  ChatMessage({
    required this.sender,
    required this.content,
    required this.timestamp,
  });
}

class Discussion {
  final String id;
  final DateTime dateCreation;
  final List<ChatHistoryMessage> messages;

  Discussion({
    required this.id,
    required this.dateCreation,
    required this.messages,
  });

  factory Discussion.fromJson(Map<String, dynamic> json) {
    return Discussion(
      id: json['id'].toString(),
      dateCreation: DateTime.parse(json['date_creation']),
      messages:
          (json['messages'] as List)
              .map((msg) => ChatHistoryMessage.fromJson(msg))
              .toList(),
    );
  }
}

class ChatHistoryMessage {
  final String question;
  final String reponse;
  final DateTime date;

  ChatHistoryMessage({
    required this.question,
    required this.reponse,
    required this.date,
  });

  factory ChatHistoryMessage.fromJson(Map<String, dynamic> json) {
    return ChatHistoryMessage(
      question: json['question'],
      reponse: json['reponse'],
      date: DateTime.parse(json['date']),
    );
  }
}

class ChatBubble extends StatelessWidget {
  final String text;
  final bool isMe;
  final DateTime timestamp;

  const ChatBubble({
    Key? key,
    required this.text,
    required this.isMe,
    required this.timestamp,
  }) : super(key: key);

  Future<void> _onOpenLink(BuildContext context, LinkableElement link) async {
    final Uri url = Uri.parse(link.url);

    // Vérifier que le schéma est http ou https
    if ((url.scheme == 'http' || url.scheme == 'https') &&
        await canLaunchUrl(url)) {
      await launchUrl(url, mode: LaunchMode.externalApplication);
    } else {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text("Impossible d'ouvrir le lien : ${link.url}")),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Align(
      alignment: isMe ? Alignment.centerRight : Alignment.centerLeft,
      child: Container(
        margin: const EdgeInsets.symmetric(vertical: 4),
        padding: const EdgeInsets.all(12),
        constraints: BoxConstraints(
          maxWidth: MediaQuery.of(context).size.width * 0.75,
        ),
        decoration: BoxDecoration(
          color: isMe ? Colors.blueAccent : Colors.grey[300],
          borderRadius: BorderRadius.circular(16),
        ),
        child: Column(
          crossAxisAlignment:
              isMe ? CrossAxisAlignment.end : CrossAxisAlignment.start,
          children: [
            isMe
                ? Text(text, style: const TextStyle(color: Colors.white))
                : Linkify(
                  text: text,
                  onOpen: (link) => _onOpenLink(context, link),
                  style: const TextStyle(color: Colors.black87),
                  linkStyle: const TextStyle(
                    color: Colors.blue,
                    decoration: TextDecoration.underline,
                  ),
                ),
            const SizedBox(height: 4),
            Text(
              DateFormat('HH:mm').format(timestamp),
              style: TextStyle(
                fontSize: 10,
                color: isMe ? Colors.white70 : Colors.black54,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class NavigationDrawer extends StatelessWidget {
  final String nomUtilisateur;

  const NavigationDrawer({Key? key, required this.nomUtilisateur})
    : super(key: key);

  @override
  Widget build(BuildContext context) {
    return Drawer(
      child: Column(
        children: [_buildHeader(context), _buildMenuItems(context)],
      ),
    );
  }

  Widget _buildHeader(BuildContext context) {
    return UserAccountsDrawerHeader(
      decoration: BoxDecoration(
        color: Colors.red,
        gradient: LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [Colors.red, Colors.red.shade700],
        ),
      ),
      accountName: Text(
        nomUtilisateur,
        style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
      ),
      accountEmail: const Text('En ligne', style: TextStyle(fontSize: 14)),
      currentAccountPicture: const CircleAvatar(
        backgroundColor: Colors.white,
        backgroundImage: AssetImage('lib/images/logo.png'),
      ),
    );
  }

  Widget _buildMenuItems(BuildContext context) {
    return Expanded(
      child: ListView(
        padding: EdgeInsets.zero,
        children: [
          _buildListTile(
            context,
            icon: Icons.chat_bubble_outline,
            title: 'Chatbot',
            onTap: () => Navigator.pop(context),
          ),
          const Divider(height: 1),
          _buildListTile(
            context,
            icon: Icons.logout,
            title: 'Déconnexion',
            isDestructive: true,
            onTap: () => _confirmLogout(context),
          ),
        ],
      ),
    );
  }

  Widget _buildListTile(
    BuildContext context, {
    required IconData icon,
    required String title,
    required VoidCallback onTap,
    bool isDestructive = false,
  }) {
    return ListTile(
      leading: Icon(icon, color: isDestructive ? Colors.red : Colors.red),
      title: Text(
        title,
        style: TextStyle(color: isDestructive ? Colors.red : Colors.black87),
      ),
      onTap: onTap,
      contentPadding: const EdgeInsets.symmetric(horizontal: 24),
      minLeadingWidth: 24,
    );
  }

  Future<void> _confirmLogout(BuildContext context) async {
    final shouldLogout = await showDialog<bool>(
      context: context,
      builder:
          (context) => AlertDialog(
            title: const Text('Confirmer la déconnexion'),
            content: const Text('Voulez-vous vraiment vous déconnecter ?'),
            actions: [
              TextButton(
                onPressed: () => Navigator.pop(context, false),
                child: const Text('Annuler'),
              ),
              TextButton(
                onPressed: () => Navigator.pop(context, true),
                child: const Text(
                  'Déconnexion',
                  style: TextStyle(color: Colors.red),
                ),
              ),
            ],
          ),
    );

    if (shouldLogout ?? false) {
      try {
        final response = await http.post(
          Uri.parse('http://$serverIp:8000/auth/logout'),
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({'username': nomUtilisateur}),
        );

        if (response.statusCode == 200) {
          Navigator.of(context).pushAndRemoveUntil(
            MaterialPageRoute(builder: (context) => const LoginPage()),
            (route) => false,
          );
        } else {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('Erreur lors de la déconnexion.')),
          );
        }
      } catch (e) {
        ScaffoldMessenger.of(
          context,
        ).showSnackBar(SnackBar(content: Text('Erreur réseau : $e')));
      }
    }
  }
}
