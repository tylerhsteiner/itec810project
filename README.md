# ITEC 810 Project

## Personal Finance Manager

A desktop expense tracking application built with Python and Tkinter.

The application allows users to add, edit, delete, restore, organize, summarize, and visualize expense data. Expense and category information is stored locally using JSON files.

## Features

• Add expenses with a description, amount, and category  
• Add an expense by clicking **Add Expense** or pressing **Enter**  
• Validate required fields and expense amounts  
• Prevent zero or negative expense amounts  
• Display expenses in a table  
• Select and delete one or more expenses  
• Restore previously deleted expenses  
• Edit an existing expense  
• Double click an expense to open the Edit Expense window  
• Add custom expense categories  
• Manage categories through the **Edit Categories** window  
• Delete existing categories  
• Save custom categories for future application sessions  
• Disable actions when they are not valid for the current application state  
• View spending totals by category  
• Visualize spending with a pie chart  
• Save and load expense data using JSON  
• Maintain a minimum usable window size  
• Allow vertical window resizing while maintaining a fixed width  

## Technologies

• Python 3  
• Tkinter / ttk  
• Matplotlib  
• JSON  

## Requirements

Python 3 and Tkinter must be available on the system.

The recommended method is to use the project virtual environment.

From the project directory:

```bash
source .venv/bin/activate
```

Verify that the virtual environment is active:

```bash
which python
```

The path should point to the project `.venv` directory.

Install Matplotlib in the active virtual environment if needed:

```bash
python -m pip install matplotlib
```

## Running the Application

From the project directory:

```bash
source .venv/bin/activate
python main.py
```

The Personal Finance Manager window will open.

If the application reports:

```text
ModuleNotFoundError: No module named 'matplotlib'
```

confirm that the virtual environment is active and run:

```bash
python -m pip install matplotlib
```

## Basic Usage

### Add an Expense

1. Enter an expense description.
2. Enter an amount greater than zero.
3. Select or enter a category.
4. Click **Add Expense** or press **Enter**.

The expense appears in the table and is saved automatically.

### Edit an Expense

1. Select one expense in the table.
2. Click **Edit Expense** or double click the expense.
3. Change the description, amount, or category.
4. Click **Save** or press **Enter**.

Click **Cancel** or press **Escape** to close the Edit Expense window without saving changes.

Only one expense can be edited at a time.

### Delete Expenses

1. Select one or more expenses in the table.
2. Click **Delete Expense(s)**.

The selected expenses are removed from the active expense table and become available through the Restore feature.

### Restore Deleted Expenses

1. Click **Restore Expense**.
2. Review the deleted expenses.
3. Select the expense or expenses to restore.
4. Complete the restore action.

Restored expenses are returned to the active expense list.

Restored expenses may be added to the end of the list rather than their original position.

### Add a Category

A new category can be entered directly into the Category field when adding or editing an expense.

New categories are added to the available category list and stored for future application sessions.

Categories can also be added through the **Edit Categories** window.

### Manage Categories

Click **Edit Categories** to view the current category list.

From this window, users can:

• Add a new category  
• Select and delete an existing category  

Deleting a category removes it from the available category list but does not change existing expenses already assigned to that category.

### View Spending Summary

Click **Show Summary** to display total spending for each category.

The option is disabled when no expense data exists.

### Visualize Spending

Click **Visualize Spending** to display a pie chart showing the percentage of spending associated with each category.

The option is disabled when no expense data exists.

## Input Validation

The application checks expense information before saving it.

• All expense fields must contain a value  
• The amount must be a valid number  
• The amount must be greater than zero  
• Only one expense may be edited at a time  
• Actions are disabled when the required selection or data is not available  

If invalid information is entered, the application displays an error or warning message.

## Data Storage

Expense data is stored locally in:

```text
expenses.json
```

Each active expense stores:

• Description  
• Amount  
• Category  

Custom category information is stored locally in:

```text
categories.json
```

The application also maintains the information required to support restoration of deleted expenses.

Saved expense and category information is automatically loaded when the application starts.

## Version Status

### v0.8.0

v0.8.0 is the stable working baseline and includes:

• Add Expense  
• Edit Expense  
• Delete Expense  
• Restore Deleted Expenses  
• Add and delete categories  
• Input validation  
• Spending summary and visualization  
• UI resizing and usability improvements  
• JSON persistence  

### v1.0.0 Development

Additional development toward v1.0.0 includes:

• Column sorting  
• Transaction date support  
• Category renaming  
• Final regression testing  
• Updated documentation and release preparation  

Features listed under v1.0.0 development should not be considered part of the stable v0.8.0 release until they have been integrated and tested.