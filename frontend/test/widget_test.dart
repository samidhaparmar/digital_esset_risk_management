import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'package:institutional_digital_asset_surveillance_terminal/core/app.dart';
import 'package:institutional_digital_asset_surveillance_terminal/core/storage/shared_preferences_provider.dart';

void main() {
  testWidgets('renders login screen', (tester) async {
    SharedPreferences.setMockInitialValues({});
    final preferences = await SharedPreferences.getInstance();

    await tester.pumpWidget(
      ProviderScope(
        overrides: [
          sharedPreferencesProvider.overrideWithValue(preferences),
        ],
        child: const SurveillanceRiskTerminalApp(),
      ),
    );

    expect(find.text('Analyst Login'), findsOneWidget);
  });
}
