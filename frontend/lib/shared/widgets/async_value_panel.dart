import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

class AsyncValuePanel<T> extends StatelessWidget {
  const AsyncValuePanel({
    required this.value,
    required this.data,
    this.loadingMessage,
    this.errorMessage,
    super.key,
  });

  final AsyncValue<T> value;
  final Widget Function(T data) data;
  final String? loadingMessage;
  final String? errorMessage;

  @override
  Widget build(BuildContext context) {
    return value.when(
      data: data,
      loading: () => Container(
        width: double.infinity,
        padding: const EdgeInsets.all(24),
        decoration: BoxDecoration(
          color: const Color(0xFF0F172B),
          borderRadius: BorderRadius.circular(14),
          border: Border.all(color: const Color(0xFF22304F)),
        ),
        child: Center(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const SizedBox(
                width: 22,
                height: 22,
                child: CircularProgressIndicator(strokeWidth: 2.4),
              ),
              if (loadingMessage != null) ...[
                const SizedBox(height: 12),
                Text(
                  loadingMessage!,
                  style: Theme.of(context).textTheme.bodySmall?.copyWith(
                    color: const Color(0xFF94A6C8),
                  ),
                  textAlign: TextAlign.center,
                ),
              ],
            ],
          ),
        ),
      ),
      error: (error, stackTrace) => Container(
        width: double.infinity,
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: const Color(0xFF22151E),
          borderRadius: BorderRadius.circular(14),
          border: Border.all(color: const Color(0xFF5E2735)),
        ),
        child: Text(
          '${errorMessage ?? 'Unable to load terminal data right now.'}\n$error',
          style: Theme.of(context).textTheme.bodyMedium?.copyWith(
            color: const Color(0xFFFF8A80),
          ),
        ),
      ),
    );
  }
}
