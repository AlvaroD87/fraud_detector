import React, { useState } from 'react'
import { useFraudTransactions } from '../hooks/useFraudTransactions'
import { flexRender, tableFeatures, useTable, type ColumnDef } from '@tanstack/react-table'
import type TransactionEnriched from '../interfaces/TransactionEnriched'

// 3. New in v9: declare which features this table uses (none yet)
const features = tableFeatures({})

// 4. Define your columns
const columns: Array<ColumnDef<typeof features, TransactionEnriched>> = [
    {
        accessorKey: 'user_id',
        header: 'User ID',
        cell: (info) => info.getValue(),
    },
    {
        accessorKey: 'froud_score',
        header: 'Froud Score',
        cell: (info) => info.getValue<number>().toFixed(2),
    },
    {
        accessorKey: 'froud_reasons',
        header: 'Froud Reasons',
        cell: (info) => {
            const reasons = info.getValue<string[]>() || []
            return (
                <div className="flex flex-wrap gap-1 max-w-xs">
                    {reasons.map((reason, idx) => (
                        <span key={idx} className="bg-slate-100 text-slate-700 text-xs px-2 py-0.5 rounded border border-slate-200">
                            {reason}
                        </span>
                    ))}
                </div>
            )
        },
    },
    {
        accessorKey: 'transactions',
        header: 'Associated Transactions',
        cell: (info) => {
            const transactionsList = info.getValue<TransactionEnriched['transactions']>() || []
            const rowId = info.row.id

            // Retrieve collapse state passed down through meta context
            const { expandedRows, toggleRow } = info.table.options.meta as {
                expandedRows: Record<string, boolean>
                toggleRow: (id: string) => void
            }

            const isExpanded = expandedRows[rowId] ?? false

            if (transactionsList.length === 0) {
                return <span className="text-slate-400 text-xs italic">No transactions found</span>
            }

            return (
                <div className="space-y-2 max-w-md">
                    {/* Toggle Button */}
                    <button
                        onClick={() => toggleRow(rowId)}
                        className="flex items-center gap-1.5 text-xs font-medium text-indigo-600 hover:text-indigo-800 bg-indigo-50 hover:bg-indigo-100 px-2.5 py-1 rounded border border-indigo-200 transition-colors cursor-pointer"
                    >
                        <span>{isExpanded ? '▼ Hide Transactions' : '▶ View Transactions'}</span>
                        <span className="bg-indigo-200 text-indigo-800 text-[10px] px-1.5 py-0.2 rounded-full font-bold">
                            {transactionsList.length}
                        </span>
                    </button>

                    {/* Collapsible Content */}
                    {isExpanded && (
                        <div className="space-y-2 pt-1 animate-fadeIn">
                            {transactionsList.map((item) => {
                                const txn = item.transaction
                                return (
                                    <div 
                                        key={item.id} 
                                        className="p-2 border border-slate-200 rounded-md bg-slate-50 text-xs space-y-1 shadow-xs"
                                    >
                                        <div className="flex justify-between items-center font-medium text-slate-800">
                                            <span className="font-mono text-indigo-600">{txn.transaction_id}</span>
                                            <span className="font-bold text-slate-900">
                                                {txn.amount} {txn.currency}
                                            </span>
                                        </div>
                                        <div className="flex justify-between text-slate-500 text-[11px]">
                                            <span>📍 {txn.location}</span>
                                            <span>🕒 {new Date(txn.timestamp * 1000).toLocaleString()}</span>
                                        </div>
                                    </div>
                                )
                            })}
                        </div>
                    )}
                </div>
            )
        },
    }
]

const FraudTransactionList = () => {
    
    const {data: fraudTransactions, isLoading, error} = useFraudTransactions()

    // State to track expanded rows by row ID
    const [expandedRows, setExpandedRows] = useState<Record<string, boolean>>({})

    const toggleRow = (id: string) => {
        setExpandedRows((prev) => ({
            ...prev,
            [id]: !prev[id],
        }))
    }

    const table = useTable({
        key: 'fraud-transaction-table', // needed for devtools, omit if you don't want to use the devtools
        features,
        columns,
        data: fraudTransactions,
        // Pass expansion state and handler via table meta
        meta: {
            expandedRows,
            toggleRow,
        },
    })
    
    if (isLoading) {
        return (
          <div className="flex flex-col justify-center items-center min-h-[300px] text-slate-500 gap-2">
            <div className="w-8 h-8 border-4 border-slate-200 border-t-indigo-600 rounded-full animate-spin" />
            <span>Loading flagged fraud transactions...</span>
          </div>
        )
    }
    
    if (error) {
        return (
            <div className="p-4 bg-red-50 border border-red-200 text-red-700 rounded-lg flex items-center gap-3">
            <div>
                <h4 className="font-semibold">Failed to fetch fraud transactions</h4>
                <p className="text-sm">{error.message}</p>
            </div>
            </div>
        )
    }

    return (
        <div className="p-4">
            <table className="w-full text-left border-collapse border border-slate-200">
                <thead className="bg-slate-100">
                    {table.getHeaderGroups().map((headerGroup) => (
                        <tr key={headerGroup.id}>
                            {headerGroup.headers.map((header) => (
                                <th key={header.id} className="p-2 border border-slate-200">
                                    {flexRender(header.column.columnDef.header, header.getContext())}
                                </th>
                            ))}
                        </tr>
                    ))}
                </thead>
                <tbody>
                    {table.getRowModel().rows.map((row) => (
                        <tr key={row.id} className="hover:bg-slate-50">
                            {row.getAllCells().map((cell) => (
                                <td key={cell.id} className="p-2 border border-slate-200">
                                    {flexRender(cell.column.columnDef.cell, cell.getContext())}
                                </td>
                            ))}
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    )
}

export default FraudTransactionList